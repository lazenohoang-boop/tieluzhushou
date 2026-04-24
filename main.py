"""
项目入口文件

使用方法:
1. 首先执行PowerShell脚本移动文件: .\refactor.ps1
2. 然后执行Python脚本更新导入: python update_imports.py
3. 启动应用: python -m uvicorn backend.core.app:app --reload
"""

if __name__ == "__main__":
    import uvicorn
    import os
    
    # 将backend目录添加到Python路径
    import sys
    from pathlib import Path
    backend_dir = Path(__file__).parent / "backend"
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    
    uvicorn.run(
        "core.app:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )