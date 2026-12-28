Feature: Self healing and escape guards

  @host-hardware @rsi
  Scenario: Service recovery
    Given a stopped test service
    When evaluate `config/prometheus/ouros-alerts.yml` before and after recovery
    Then OurosServiceDown fires then clears

  @host-hardware @rsi
  Scenario: Regression guard
    Given a review finding with a reproducer
    When record REQUEST_CHANGES through `scripts/system/ouros-review-escape record` and replay the reproducer
    Then the guard fails before repair and passes after repair
    And `scripts/system/ouros-review-escape summary` includes the finding
