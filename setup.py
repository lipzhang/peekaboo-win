from setuptools import setup, find_packages

setup(
    name="peekaboo-win",
    version="0.1.0",
    description="Windows版AI视觉-动作系统 - Peekaboo的Windows移植",
    author="MiMo Code Agent",
    author_email="mimo@xiaomi.com",
    url="https://github.com/user/peekaboo-win",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pyautogui>=0.9.53",
        "Pillow>=9.0",
        "mss>=6.0",
        "uiautomation>=2.0",
        "pywin32>=300",
        "pyperclip>=1.8",
    ],
    entry_points={
        "console_scripts": [
            "peekaboo=peekaboo_win.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords="ai agent computer-use automation windows screenshot ui",
)
