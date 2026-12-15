from glob import glob

from setuptools import setup

package_name = "autorace_perception"

setup(
    name=package_name,
    version="1.0.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", glob("launch/*.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Melani Arakkal Lazar",
    description="TurtleBot3 AutoRace perception and driving",
    license="MIT",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["autorace_node = autorace_perception.autorace_node:main"]},
)
