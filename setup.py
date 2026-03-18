from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="datamapperx",
    version="0.1.0",
    author="datamapperx contributors",
    author_email="example@example.com",
    description="A reusable Python library that maps dictionary data to Python objects.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/datamapperx",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
)
