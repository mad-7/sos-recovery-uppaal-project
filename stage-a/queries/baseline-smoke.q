// C01: Some completion is possible
E<> R0.DeliveryComplete or R1.DeliveryComplete or R2.DeliveryComplete

// C02: SOS antecedent coverage
E<> R0.BatteryFailure or R1.BatteryFailure or R2.BatteryFailure

// C03: HELP antecedent coverage
E<> R0.HelpMode or R1.HelpMode or R2.HelpMode

// C04: Recovery rendezvous coverage
E<> R0.RecoveryHandover or R1.RecoveryHandover or R2.RecoveryHandover

// C05: Cooperative delivery coverage
E<> R0.CoordinatedDelivery or R1.CoordinatedDelivery or R2.CoordinatedDelivery

// C06: Explicit failure coverage
E<> deliveryCoordinator.FailedDelivery

// C07: A counted terminal outcome is possible
E<> success + fail > 0

// S01: Operational deadlock check
A[] not deadlock

// S02: Battery nonnegativity in abstract units
A[] forall (r:int[0,N_ROBOTS-1]) battery[r] >= 0

// S03: Valid primary index during assignment
A[] deliveryCoordinator.AssigningRobot imply best_robot >= 0 and best_robot < N_ROBOTS

// L01: Robot 0 eventually exits SOS via reset; does not prove package delivery
R0.BatteryFailure --> R0.reset

// L02: Robot 1 eventually exits SOS via reset
R1.BatteryFailure --> R1.reset

// L03: Robot 2 eventually exits SOS via reset
R2.BatteryFailure --> R2.reset
