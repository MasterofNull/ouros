Feature: Autonomous factory

  @vm-verifiable @factory
  Scenario: Guest delivery
    Given a guest-only change
    When verify with `scripts/system/ouros-vm verify` and submit via `scripts/ai/aq-land --auto-merge`
    Then merge requires passing CI and independent review

  @vm-verifiable @factory
  Scenario: Receipt rejection
    Given a revoked review receipt
    When request merge through `scripts/ai/aq-land`
    Then the merge is refused
