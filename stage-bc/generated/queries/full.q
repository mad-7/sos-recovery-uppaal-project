// C1
E<> accepted
// C2
E<> pickup_seen
// C3
E<> sos_seen
// C4
E<> help_seen
// C5
E<> transfer_seen
// C6
E<> recovery_aborted
// C7
E<> mission_success
// C8
E<> mission_failed
// C9
E<> help_active
// C10
E<> helper_assigned
// C11
E<> recoveryObserver.Watching
// P1
A[] (deadlock imply (mission_success or mission_failed))
// P2a
A[] forall (i : int[0,N-1]) forall (j : int[0,N-1]) (i != j imply not (carrier[i] and carrier[j]))
// P2b
A[] forall (i : int[0,N-1]) (carrier[i] imply owner == i)
// P3a
A[] (helper_assigned imply helper_eligible_at_assignment)
// P3b
A[] (helper_assigned imply (helper >= 0 and helper != primary))
// P4
accepted --> (mission_success or mission_failed)
// P5
sos_pending --> (transfer_confirmed or recovery_aborted)
// P7a
A[] (mission_success imply delivered_at_goal)
// P7b
A[] not (mission_success and mission_failed)
// P8
A[] (help_active imply (helper != primary and owner == primary))
// T1
A[] not transfer_before_ack
// T2
A[] not duplicate_effect
// E1
A[] forall (i : int[0,N-1]) energy_spent[i] == BATTERY0[i] - battery[i]
// G1
accepted --> mission_success
// P6
A[] not recoveryObserver.Error
// L1
sup{recoveryObserver.Watching and not transfer_confirmed and not recovery_aborted}: recoveryObserver.xr
// M1
sup{mission_success}: final_battery
