"""Milvus client utilities for collection management and retrieval."""

import os

from dotenv import load_dotenv
from pymilvus import AnnSearchRequest, DataType, MilvusClient, RRFRanker


load_dotenv()


class MilvusManager:
    """Manage Milvus collection lifecycle and retrieval operations."""

    def __init__(self):
        self.host = os.getenv("MILVUS_HOST", "localhost")
        self.port = os.getenv("MILVUS_PORT", "19530")
        self.collection_name = os.getenv("MILVUS_COLLECTION", "embeddings_collection")
        self.uri = f"http://{self.host}:{self.port}"
        self.client = None

    def _get_client(self) -> MilvusClient:
        # Lazy-create the client so app startup is not blocked by transient Milvus issues.
        if self.client is None:
            self.client = MilvusClient(uri=self.uri)
        return self.client

    def _reset_client(self) -> None:
        self.client = None

    @staticmethod
    def _is_closed_channel_error(exc: Exception) -> bool:
        message = str(exc).lower()
        return "closed channel" in message or "rpc on closed channel" in message

    def _run_with_retry(self, operation):
        try:
            return operation(self._get_client())
        except Exception as exc:
            if not self._is_closed_channel_error(exc):
                raise
            print("[Milvus] Detected closed channel, recreating client and retrying once")
            self._reset_client()
            return operation(self._get_client())

    @staticmethod
    def _extract_hit_field(hit, name: str, default=None):
        if isinstance(hit, dict):
            if name in hit:
                return hit.get(name, default)
            entity = hit.get("entity")
            if isinstance(entity, dict):
                return entity.get(name, default)
        return default

    def init_collection(self, dense_dim: int = 1024, recreate: bool = False):
        """
        Initialize the Milvus collection for dense + sparse hybrid retrieval.

        :param dense_dim: Dense embedding dimension.
        :param recreate: Whether to force-drop and recreate the collection.
        """

        def _init(client: MilvusClient):
            if client.has_collection(self.collection_name):
                if recreate:
                    print(f"[Milvus] Dropping old collection: {self.collection_name}")
                    client.drop_collection(self.collection_name)
                else:
                    return

            print(f"[Milvus] Creating collection: {self.collection_name} (dim={dense_dim})")
            schema = client.create_schema(auto_id=True, enable_dynamic_field=True)

            schema.add_field("id", DataType.INT64, is_primary=True, auto_id=True)
            schema.add_field("dense_embedding", DataType.FLOAT_VECTOR, dim=dense_dim)
            schema.add_field("sparse_embedding", DataType.SPARSE_FLOAT_VECTOR)

            schema.add_field("text", DataType.VARCHAR, max_length=2000)
            schema.add_field("filename", DataType.VARCHAR, max_length=255)
            schema.add_field("file_type", DataType.VARCHAR, max_length=50)
            schema.add_field("file_path", DataType.VARCHAR, max_length=1024)
            schema.add_field("page_number", DataType.INT64)
            schema.add_field("chunk_idx", DataType.INT64)
            schema.add_field(
                "candidate_images_json",
                DataType.VARCHAR,
                max_length=20000,
                nullable=True,
                default_value="[]",
            )

            schema.add_field("chunk_id", DataType.VARCHAR, max_length=512)
            schema.add_field("parent_chunk_id", DataType.VARCHAR, max_length=512)
            schema.add_field("root_chunk_id", DataType.VARCHAR, max_length=512)
            schema.add_field("chunk_level", DataType.INT64)

            index_params = client.prepare_index_params()
            index_params.add_index(
                field_name="dense_embedding",
                index_type="HNSW",
                metric_type="IP",
                params={"M": 16, "efConstruction": 256},
            )
            index_params.add_index(
                field_name="sparse_embedding",
                index_type="SPARSE_INVERTED_INDEX",
                metric_type="IP",
                params={"drop_ratio_build": 0.2},
            )

            client.create_collection(
                collection_name=self.collection_name,
                schema=schema,
                index_params=index_params,
            )

        return self._run_with_retry(_init)

    def insert(self, data: list[dict]):
        """Insert rows into Milvus."""
        return self._run_with_retry(lambda client: client.insert(self.collection_name, data))

    def query(self, filter_expr: str = "", output_fields: list[str] = None, limit: int = 10000):
        """Query rows from Milvus."""
        return self._run_with_retry(
            lambda client: client.query(
                collection_name=self.collection_name,
                filter=filter_expr,
                output_fields=output_fields or ["filename", "file_type"],
                limit=limit,
            )
        )

    def get_chunks_by_ids(self, chunk_ids: list[str]) -> list[dict]:
        """Fetch chunks by chunk_id for auto-merging parent retrieval."""
        ids = [item for item in chunk_ids if item]
        if not ids:
            return []
        quoted_ids = ", ".join([f'"{item}"' for item in ids])
        filter_expr = f"chunk_id in [{quoted_ids}]"
        return self.query(
            filter_expr=filter_expr,
            output_fields=[
                "text",
                "filename",
                "file_type",
                "page_number",
                "chunk_id",
                "parent_chunk_id",
                "root_chunk_id",
                "chunk_level",
                "chunk_idx",
            ],
            limit=len(ids),
        )

    def hybrid_retrieve(
        self,
        dense_embedding: list[float],
        sparse_embedding: dict,
        top_k: int = 5,
        rrf_k: int = 60,
        filter_expr: str = "",
    ) -> list[dict]:
        """Hybrid retrieval using dense + sparse vectors and RRF reranking."""
        output_fields = [
            "text",
            "filename",
            "file_type",
            "page_number",
            "chunk_id",
            "parent_chunk_id",
            "root_chunk_id",
            "chunk_level",
            "chunk_idx",
        ]

        dense_search = AnnSearchRequest(
            data=[dense_embedding],
            anns_field="dense_embedding",
            param={"metric_type": "IP", "params": {"ef": 64}},
            limit=top_k * 2,
            expr=filter_expr,
        )
        sparse_search = AnnSearchRequest(
            data=[sparse_embedding],
            anns_field="sparse_embedding",
            param={"metric_type": "IP", "params": {"drop_ratio_search": 0.2}},
            limit=top_k * 2,
            expr=filter_expr,
        )

        reranker = RRFRanker(k=rrf_k)
        results = self._run_with_retry(
            lambda client: client.hybrid_search(
                collection_name=self.collection_name,
                reqs=[dense_search, sparse_search],
                ranker=reranker,
                limit=top_k,
                output_fields=output_fields,
            )
        )

        formatted_results = []
        for hits in results:
            for hit in hits:
                formatted_results.append(
                    {
                        "id": self._extract_hit_field(hit, "id"),
                        "text": self._extract_hit_field(hit, "text", ""),
                        "filename": self._extract_hit_field(hit, "filename", ""),
                        "file_type": self._extract_hit_field(hit, "file_type", ""),
                        "page_number": self._extract_hit_field(hit, "page_number", 0),
                        "chunk_id": self._extract_hit_field(hit, "chunk_id", ""),
                        "parent_chunk_id": self._extract_hit_field(hit, "parent_chunk_id", ""),
                        "root_chunk_id": self._extract_hit_field(hit, "root_chunk_id", ""),
                        "chunk_level": self._extract_hit_field(hit, "chunk_level", 0),
                        "chunk_idx": self._extract_hit_field(hit, "chunk_idx", 0),
                        "score": self._extract_hit_field(hit, "distance", 0.0),
                    }
                )

        return formatted_results

    def dense_retrieve(self, dense_embedding: list[float], top_k: int = 5, filter_expr: str = "") -> list[dict]:
        """Dense-only fallback retrieval."""
        results = self._run_with_retry(
            lambda client: client.search(
                collection_name=self.collection_name,
                data=[dense_embedding],
                anns_field="dense_embedding",
                search_params={"metric_type": "IP", "params": {"ef": 64}},
                limit=top_k,
                output_fields=[
                    "text",
                    "filename",
                    "file_type",
                    "page_number",
                    "chunk_id",
                    "parent_chunk_id",
                    "root_chunk_id",
                    "chunk_level",
                    "chunk_idx",
                ],
                filter=filter_expr,
            )
        )

        formatted_results = []
        for hits in results:
            for hit in hits:
                formatted_results.append(
                    {
                        "id": self._extract_hit_field(hit, "id"),
                        "text": self._extract_hit_field(hit, "text", ""),
                        "filename": self._extract_hit_field(hit, "filename", ""),
                        "file_type": self._extract_hit_field(hit, "file_type", ""),
                        "page_number": self._extract_hit_field(hit, "page_number", 0),
                        "chunk_id": self._extract_hit_field(hit, "chunk_id", ""),
                        "parent_chunk_id": self._extract_hit_field(hit, "parent_chunk_id", ""),
                        "root_chunk_id": self._extract_hit_field(hit, "root_chunk_id", ""),
                        "chunk_level": self._extract_hit_field(hit, "chunk_level", 0),
                        "chunk_idx": self._extract_hit_field(hit, "chunk_idx", 0),
                        "score": self._extract_hit_field(hit, "distance", 0.0),
                    }
                )

        return formatted_results

    def delete(self, filter_expr: str):
        """Delete rows from Milvus."""
        return self._run_with_retry(
            lambda client: client.delete(
                collection_name=self.collection_name,
                filter=filter_expr,
            )
        )

    def has_collection(self) -> bool:
        """Check whether the collection exists."""
        return self._run_with_retry(lambda client: client.has_collection(self.collection_name))

    def drop_collection(self):
        """Drop the collection."""

        def _drop(client: MilvusClient):
            if client.has_collection(self.collection_name):
                client.drop_collection(self.collection_name)

        return self._run_with_retry(_drop)
