from setuptools import setup

package_name = 'perception_nodes'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'opencv-python'],
    zip_safe=True,
    maintainer='joel',
    maintainer_email='joel@example.com',
    description='Perception nodes for drone vision',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'red_object_detector = perception_nodes.red_object_detector:main',
        ],
    },
)
