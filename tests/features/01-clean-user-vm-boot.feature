Feature: Clean user ephemeral boot

  @vm-verifiable @boot
  Scenario: Fresh guest
    Given a clean user with an empty home
    When run `scripts/system/ouros-vm verify`
    Then the guest boots and verification exits zero

  @vm-verifiable @boot
  Scenario: Boot health
    Given the newly booted guest
    When collect `scripts/system/ouros-live-flush --json`
    Then zero units have failed and the boot receipt passes
