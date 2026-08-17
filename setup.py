from setuptools import find_packages, setup

setup(
    name="graphql-idor-toolkit",
    version="0.1.0",
    description="Schema-aware IDOR discovery and PoC generation for GraphQL APIs",
    packages=find_packages(exclude=("tests",)),
    install_requires=["requests>=2.31.0"],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "graphql-idor=graphql_idor.cli:main",
        ],
    },
)
