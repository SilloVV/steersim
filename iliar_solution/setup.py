from setuptools import setup

package_name = "iliar_solution"

setup(
    name=package_name,
    version="0.0.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", ["config/gui.rviz"]),
        (
            "share/" + package_name + "/launch",
            [
                "launch/simu_gui.launch.xml",
                "launch/rviz_gui.launch.xml",
                "launch/teleop.launch.xml",
                "launch/iliar_record.launch.xml",
                "launch/autopilot.launch.xml",
                "launch/autopilot_teleop.launch.xml",
                "launch/experimentation.launch.xml",
                "launch/pid.launch.xml",
            ],
        ),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="chiadmi2u, nakib1u",
    maintainer_email="salma.chiadmi6@etu.univ-lorraine.fr, wassil.nakib1@etu.univ-lorraine.fr",
    description="Package: conduite autonome",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "teleop_command = iliar_solution.teleop_command:main",
            "record_dataset = iliar_solution.record_dataset:main",
            "autopilot = iliar_solution.autopilot:main",
            "command_mux = iliar_solution.command_mux:main",
            "path_dilater = iliar_solution.path_dilater:main",
            "path_publisher = iliar_solution.path_publisher:main",
            "dist_to_path = iliar_solution.dist_to_path:main",
            "scorer = iliar_solution.scorer:main",
            "traveled_distance = iliar_solution.traveled_distance:main",
            "display_distance = iliar_solution.display_distance:main",
            "path_follower = iliar_solution.path_follower:main",
        ],
    },
)
