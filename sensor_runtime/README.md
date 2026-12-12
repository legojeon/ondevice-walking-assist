# Sensor tools

After [environment setup](../ENVIRONMENT.md) steps 1 and 3, build the ToF recorder from the repository root.

```bash
cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build
cmake --build sensor_runtime/tof_experiment/build -j4
```

Each sensor can be used by only one program at a time.

- [Person distance measurement](../experiments/person_distance/README.md)
- [ToF-only accuracy](tof_experiment/accuracy/README.md)
- [Radar viewer](mmwave_experiment/radar-combined/README.md)
- [Camera–radar fusion](mmwave_experiment/radar-camera-fusion/README.md)

## Folder structure

| Path | Contents |
|---|---|
| `mmwave_experiment/` | TI IWRL6432BOOST radar driver and data processing |
| `mmwave_experiment/pymmw-iwrl6432/` | Radar UART communication, parsing and sensor configuration |
| `mmwave_experiment/radar-combined/` | Radar person tracking and static reflection visualization |
| `mmwave_experiment/radar-camera-fusion/` | Radar–camera coordinate alignment and object association |
| `tof_experiment/` | VL53L7CX ToF driver and distance data capture |
| `tof_experiment/accuracy/` | ToF distance accuracy measurement and analysis |
| `tof_experiment/captures/` | Storage for ToF recordings |
