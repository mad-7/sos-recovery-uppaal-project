// C7
E<> mission_success
// C8
E<> mission_failed
// C5
E<> transfer_seen
// P4
accepted --> (mission_success or mission_failed)
// P5
sos_pending --> (transfer_confirmed or recovery_aborted)
// P6
A[] not recoveryObserver.Error
// G1
accepted --> mission_success
// L1
sup{recoveryObserver.Watching and not transfer_confirmed and not recovery_aborted}: recoveryObserver.xr
// M1
sup{mission_success}: final_battery
