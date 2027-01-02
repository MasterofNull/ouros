Feature: command-center
  Scenario: /api/health/layered
    Given Dashboard
    When /api/health/layered
    Then real JSON
  Scenario: /api/pm/progress
    Given Dashboard
    When /api/pm/progress
    Then real JSON
  Scenario: /api/security/egress
    Given Dashboard
    When /api/security/egress
    Then real JSON
