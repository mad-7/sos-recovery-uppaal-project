// C02 SOS reachable
E<> R0.BatteryFailure or R1.BatteryFailure or R2.BatteryFailure

// C04 recovery handover reachable
E<> R0.RecoveryHandover or R1.RecoveryHandover or R2.RecoveryHandover

// Handover completes: coordinator resumes monitoring a helper-carried delivery after SOS
E<> deliveryCoordinator.MonitoringDelivery and helpR > 0

// SOS episode ends without help (explicit abort path)
E<> (R0.BatteryFailure or R1.BatteryFailure or R2.BatteryFailure) and deliveryCoordinator.Canceling

// S01 deadlock freedom
A[] not deadlock

// L01-L03 recovery resolution (now non-vacuous if C02 holds)
R0.BatteryFailure --> R0.reset
R1.BatteryFailure --> R1.reset
R2.BatteryFailure --> R2.reset
