# Architecture

The firmware separates device services from the interface and application logic.

## Device services

Services own shared peripherals such as the radio, display, and storage. Apps
request those services through a common interface.

## Applications

Each app owns its feature workflow. It uses services rather than initializing
hardware directly.
