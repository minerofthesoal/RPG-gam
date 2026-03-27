from setuptools import setup, find_packages

setup(
    name="chronicles-of-the-shattered-realm",
    version="1.0.0",
    description="A story-driven roguelike RPG with turn-based combat and card mechanics",
    author="Shattered Realm Dev Team",
    packages=find_packages(),
    install_requires=[
        "pygame>=2.5.0",
        "numpy>=1.24.0",
        "noise>=1.2.2",
    ],
    entry_points={
        "console_scripts": [
            "shattered-realm=main:main",
        ],
    },
    python_requires=">=3.10",
)
