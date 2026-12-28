Feature: Command Center

  @host-hardware @rule-23
  Scenario: Traffic classification
    Given a healthy subsystem with heartbeat only
    When inspect `dashboard/backend/api/routes/aistack.py` traffic responses before and after a real request
    Then IDLE_HEARTBEAT changes to ACTIVE_TRAFFIC

  @host-hardware @rule-23
  Scenario: Cache invalidation
    Given a warmed progress cache
    When read progress twice through `dashboard/backend/api/routes/pm.py` then change the tracker fingerprint and read again
    Then the second read reports a cache hit and the changed fingerprint forces a miss
