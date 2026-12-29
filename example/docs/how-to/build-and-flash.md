# Build and flash

Build the firmware from source, then install it on the device.

## Build the firmware

Run the build command from the project directory:

```sh
pio run -e device
```

## Flash the device

1. Connect the device with a USB data cable.
2. Select the matching serial port.
3. Run the upload task.

| Result | Next step |
| --- | --- |
| Build succeeds | Flash the device |
| Build fails | Read the first compiler error |
