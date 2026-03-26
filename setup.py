from pathlib import Path

from setuptools import find_packages, setup

README = Path(__file__).parent / "qol" / "README.md"

setup(
    name="qol",
    version="0.3.1",
    description="Small quality-of-life utilities for Python automation scripts",
    long_description=README.read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="Ginz",
    packages=find_packages(exclude=("tests", "tests.*")),
    include_package_data=True,
    zip_safe=False,
    python_requires=">=3.9",
    entry_points={"console_scripts": ["qol=qol.cli:main"]},
)
