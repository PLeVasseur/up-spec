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
Feature: String representation of uProtocol UUIDs

  Scenario Outline:
    Developers using a uProtocol language library should be able to get the
    string representation of a UUID instance as specified by uProtocol's UUID
    specification.

    [utest->req~uuid-hex-and-dash-write~1]
    [utest->req~uuid-hex-and-dash-read~1]

    Given a UUID having MSB <uuid_msb> and LSB <uuid_lsb>
    When serializing the UUID to a hyphenated string
    Then the resulting hyphenated string is <hyphenated_string>
    And the original UUID can be recreated from the hyphenated string

    Examples:
      | uuid_msb           | uuid_lsb           | hyphenated_string                    |
      | 0x0000000000017000 | 0x8010101010101a1a | 00000000-0001-7000-8010-101010101a1a |

  Scenario Outline:
    Developers using a uProtocol language library should not be able to create a UUID from a
    string that does not comply with the RFC 9562 hex-and-dash string syntax.

    In particular, malformed strings with invalid length, non-hexadecimal characters,
    missing or misplaced hyphens, or extraneous framing characters must be rejected.

    [utest->req~uuid-hex-and-dash-read~1]

    Given a UUID string representation <uuid_string>
    When deserializing the hyphenated string to a UUID
    Then the attempt fails

    Examples:
      | uuid_string                                   | reason for failure           |
      | ""                                            | empty string                 |
      | 00000000-0001-7000-8010-101010101a1           | too short (35 characters)    |
      | 00000000-0001-7000-8010-101010101a1aa         | too long (37 characters)     |
      | 00000000-0001-7000-8010-101010101a1g          | non-hex character ('g')      |
      | 00000000-0001-7000-8010-101010101z1a          | non-hex character ('z')      |
      | 00000000000170008010101010101a1a              | missing all hyphens          |
      | 000000000001-7000-8010-101010101a1a           | missing first hyphen         |
      | 00000000-0001-7000-8010101010101a1a           | missing fourth hyphen        |
      | 0000000-00001-7000-8010-101010101a1a          | misplaced first hyphen       |
      | 00000000-0001-700-08010-101010101a1a          | misplaced third hyphen       |
      | 00000000_0001_7000_8010_101010101a1a          | underscore instead of hyphen |
      | {00000000-0001-7000-8010-101010101a1a}        | extra surrounding braces     |
      | urn:uuid:00000000-0001-7000-8010-101010101a1a | unexpected urn:uuid prefix   |
