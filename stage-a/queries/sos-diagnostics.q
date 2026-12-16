// D1 handover completes (depth-first retry of the timed-out query)
E<> deliveryCoordinator.MonitoringDelivery and helpR > 0

// D2 deadlock while the coordinator waits for a handover
E<> deadlock and deliveryCoordinator.WaitHandoverSOS

// D3 deadlock with a helper stuck in RecoveryHandover below the energy threshold
E<> deadlock and ((R0.RecoveryHandover and battery[0] <= threshold) or (R1.RecoveryHandover and battery[1] <= threshold) or (R2.RecoveryHandover and battery[2] <= threshold))

// D4 any deadlock outside the handover wait
E<> deadlock and not deliveryCoordinator.WaitHandoverSOS
