#
# Copyright (c) 2025 Contributors to the Eclipse Foundation
#
# See the NOTICE file(s) distributed with this work for additional
# information regarding copyright ownership.
#
# This program and the accompanying materials are made available under the
# terms of the Apache License Version 2.0 which is available at
# https://www.apache.org/licenses/LICENSE-2.0
#
# SPDX-FileType: SOURCE
# SPDX-License-Identifier: Apache-2.0
#
Feature: String representation of endpoint identifiers (UUri)

  Scenario Outline:
    Developers using a uProtocol language library should be able to get the URI
    string representation of a UUri instance as specified by the UUri specification.
    Check every output against the writer grammar before parsing it. The example
    spelling applies when the writer emits lowercase `up:` and omits padding.
    Leading zeros on nonzero values are discouraged (dsn~uri-path-leading-zeros~1).

    [utest->req~uri-serialization-to-uri~1]
    [utest->req~uri-serialization-from-uri~1]
    [utest->dsn~uri-scheme~2]
    [utest->dsn~uri-no-query~1]
    [utest->dsn~uri-no-fragment~1]
    [utest->dsn~uri-host-only~3]
    [utest->dsn~uri-authority-mapping~2]
    [utest->dsn~uri-authority-empty~1]
    [utest->dsn~uri-path-mapping~4]
    [utest->dsn~uri-path-leading-zeros~1]
    [utest->dsn~uri-authority-mapping-from-uuri~1]
    [utest->dsn~uri-authority-non-empty-from-uuri~1]
    [utest->dsn~uri-path-ue-type-id~1]
    [utest->dsn~uri-path-ue-type-id-base16~2]
    [utest->dsn~uri-path-ue-instance-id~1]
    [utest->dsn~uri-path-ue-instance-id-base16~2]
    [utest->dsn~uri-path-ue-version-major~1]
    [utest->dsn~uri-path-ue-version-major-base16~2]
    [utest->dsn~uri-path-resource-id~1]
    [utest->dsn~uri-path-resource-id-base16~2]

    Given a UUri having authority <authority_name>
    And having entity type <type_id>
    And having entity instance <instance_id>
    And having major version <version>
    And having resource identifier <resource_id>
    When serializing the UUri to a URI
    Then the scheme is absent or equals "up" ignoring ASCII case
    And the URI has no query or fragment
    And the authority is absent for an empty <authority_name> and otherwise is exactly "//" followed by the original host <authority_name>
    And the path consists of exactly four slash-prefixed uppercase hexadecimal segments encoding <type_id>, <instance_id>, <version>, <resource_id> in that order
    And their digit widths are 1 to 4, 1 to 4, 1 to 2, and 1 to 4 respectively with zero written only as "0"
    And if the scheme spelling is "up:" and no segment has padding the URI equals <uri_string>
    And the original UUri can be recreated from the URI string

    Examples:
      | authority_name | type_id | instance_id | version | resource_id | uri_string                       |
      | ""             |  0x0001 |      0x0001 |    0x01 |      0xa1fb | up:/1/1/1/A1FB                   |
      | "192.168.5.10" |  0x0001 |      0x0001 |    0x01 |      0xa1fb | up://192.168.5.10/1/1/1/A1FB     |
      | "[2001::7]"    |  0x0001 |      0x0001 |    0x01 |      0xa1fb | up://[2001::7]/1/1/1/A1FB        |
      | "my_vin"       |  0x0001 |      0x1000 |    0x02 |      0x001a | up://my_vin/1/1000/2/1A          |
      | "*"            |  0x0101 |      0x0001 |    0xa0 |      0xa1fb | up://*/101/1/A0/A1FB             |
      | "mcu1"         |  0xFFFF |      0x0001 |    0x01 |      0xa1fb | up://mcu1/FFFF/1/1/A1FB          |
      | "vcu.my_vin"   |  0x0101 |      0x01a4 |    0x01 |      0x8000 | up://vcu.my_vin/101/1A4/1/8000   |
      | "vcu.my_vin"   |  0x0101 |      0xFFFF |    0x01 |      0xa1fb | up://vcu.my_vin/101/FFFF/1/A1FB  |
      | "vcu.my_vin"   |  0xFFFF |      0xFFFF |    0x01 |      0xa1fb | up://vcu.my_vin/FFFF/FFFF/1/A1FB |
      | "vcu.my_vin"   |  0x0101 |      0x0001 |    0x00 |      0xa1fb | up://vcu.my_vin/101/1/0/A1FB     |
      | "vcu.my_vin"   |  0x0101 |      0x0001 |    0xFF |      0xa1fb | up://vcu.my_vin/101/1/FF/A1FB    |
      | "vcu.my_vin"   |  0x0101 |      0x0001 |    0x01 |      0x0000 | up://vcu.my_vin/101/1/1/0        |
      | "vcu.my_vin"   |  0x0101 |      0x0001 |    0x01 |      0xFFFF | up://vcu.my_vin/101/1/1/FFFF     |

  Scenario: Reader tolerance does not relax writer spelling
    [utest->dsn~uri-path-accept-lowercase~1]
    [utest->dsn~uri-relative-ref-accepted~1]
    Given the scheme-less URI strings "/1/1/1/A1FB" and "/1/1/1/a1fb"
    When checking both against the writer spelling rules
    Then only "/1/1/1/A1FB" passes the writer spelling check
    And checked parsing of both yields local authority, type 1, instance 1, major 1 and resource 0xA1FB

  Scenario Outline:
    Developers using a uProtocol language library should not be able to create a UUri from a
    URI string that does not comply with the UUri specification.

    [utest->req~uri-serialization-from-uri~1]
    [utest->dsn~uri-scheme-reject~1]
    [utest->dsn~uri-no-query-reject~1]
    [utest->dsn~uri-no-fragment-reject~1]
    [utest->dsn~uri-host-only-reject~2]
    [utest->dsn~uri-entity-instance-id~2]

    Given a URI string <uri_string>
    When using checked URI parsing to deserialize the URI to a UUri
    Then the attempt fails

    Examples:
      | uri_string                            | reason for failure                                    |
      | ""                                    | not a URI                                             |
      | "  "                                  | not a URI                                             |
      | "$$"                                  | not a URI                                             |
      | "up:"                                 | not a URI                                             |
      | "up:/"                                | not a URI                                             |
      | "/"                                   | not a URI                                             |
      | "//"                                  | not a URI                                             |
      | "//vcu.my_vin"                        | just an authority                                     |
      | "//vcu.my_vin//2A/1/A1FB"             | missing entity ID                                     |
      | "//vcu.my-vin/ABCD//1/A1FB"           | missing entity instance ID                            |
      | "//vcu.my_vin/101/2A//A1FB"           | missing version                                       |
      | "up://vcu.my_vin/101/2A/1/"           | missing resource ID                                   |
      | "//vcu.my-vin/10ABCD/1/A1FB"          | legacy three-segment format with packed instance ID   |
      | "//vcu.my_vin/101/1/1/A/unexpected"   | too many path segments                                |
      | "xy://vcu.my_vin/101/1/1/A"           | unsupported scheme                                    |
      | "//vcu.my_vin/101/1/1/A?foo=bar"      | URI with query                                        |
      | "//vcu.my_vin/101/1/1/A#foo"          | URI with fragment                                     |
      | "//VCU.my-vin/101/1/1/A"              | server-based authority with upper-case letters        |
      | "//vcu.my-vin:1516/101/1/1/A"         | server-based authority with port                      |
      | "//user:pwd@vcu.my-vin/101/1/1/A"     | server-based authority with user info                 |
      | "//[2001:db87aa::8]/101/1/1/A"        | invalid IP literal authority                          |
      | "//MY_VIN/101/1/1/A"                  | registry-based authority with uppercase characters    |
      | "//reg_based:1516/101/1/1/A"          | registry-based authority name with invalid characters |
      | "up://vcu.my-vin/1G1/1/1/A1FB"        | non-hex entity type ID                                |
      | "/12345/2A/1/A1FB"                    | entity type ID exceeds max length                     |
      | "up://vcu.my-vin/101/G/1/A1FB"        | non-hex entity instance ID                            |
      | "/101/0/1/A1FB"                       | entity instance ID has zero value                     |
      | "/101/12345/1/A1FB"                   | entity instance ID exceeds max length                 |
      | "up:/101/1/G/A1FB"                    | non-hex version                                       |
      | "//vcu.my-vin/101/1/123/A1FB"         | version exceeds max length                            |
      | "/101/1/1/G1FB"                       | non-hex resource ID                                   |
      | "up://vcu.my-vin/101/1/1/12345"       | resource ID exceeds max length                        |
