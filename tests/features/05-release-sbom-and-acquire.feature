Feature: Release sterility and acquisition

  @host-hardware @security
  Scenario: Release verification
    Given a sterile release pack with SBOM and signed attestation
    When verify the pack digest using `scripts/system/ouros-acquire verify`
    Then the digest matches the attested subject and the SBOM lists the shipped components
    And the pack contains no local credentials

  @host-hardware @security
  Scenario: Corruption rejection
    Given a modified copy of the pack
    When check it against the original digest using `scripts/system/ouros-acquire verify`
    Then verification fails before installation
