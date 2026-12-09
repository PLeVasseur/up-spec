#
# Copyright (c) 2025 Contributors to the Eclipse Foundation
#
# See the NOTICE file(s) distributed with this work for additional
# information regarding copyright ownership.
#
# This program and the accompanying materials are made available under
# the terms of the Apache License Version 2.0 which is available at
# https://www.apache.org/licenses/LICENSE-2.0
#
# SPDX-FileType: SOURCE
# SPDX-License-Identifier: Apache-2.0
#
Feature: Validation of UUIDs in UAttributes

  Scenario Outline:
    A UTransport implementation should reject sending a UMessage whose UAttributes.id
    does not comply with uProtocol's UUIDv7 specification.

    In particular, sending a UMessage whose UAttributes.id has a version other than 7
    (0b0111) or a variant identifier other than 0b10 must fail with UCode.InvalidArgument.

    [utest->dsn~utransport-send-error-invalid-parameter~2]

    Given a UMessage whose UAttributes.id is parsed from <uuid_string>
    When sending the UMessage via UTransport.send
    Then the attempt fails with UCode.InvalidArgument

    Examples:
      | uuid_string                          | reason for failure     |
      | 00000000-0001-0000-8000-0000000000ab | wrong version (0b0000) |
      | 00000000-0001-1000-8000-0000000000ab | wrong version (0b0001) |
      | 00000000-0001-2000-8000-0000000000ab | wrong version (0b0010) |
      | 00000000-0001-3000-8000-0000000000ab | wrong version (0b0011) |
      | 00000000-0001-4000-8000-0000000000ab | wrong version (0b0100) |
      | 00000000-0001-5000-8000-0000000000ab | wrong version (0b0101) |
      | 00000000-0001-6000-8000-0000000000ab | wrong version (0b0110) |
      | 00000000-0001-8000-8000-0000000000ab | wrong version (0b1000) |
      | 00000000-0001-9000-8000-0000000000ab | wrong version (0b1001) |
      | 00000000-0001-a000-8000-0000000000ab | wrong version (0b1010) |
      | 00000000-0001-b000-8000-0000000000ab | wrong version (0b1011) |
      | 00000000-0001-c000-8000-0000000000ab | wrong version (0b1100) |
      | 00000000-0001-d000-8000-0000000000ab | wrong version (0b1101) |
      | 00000000-0001-e000-8000-0000000000ab | wrong version (0b1110) |
      | 00000000-0001-f000-8000-0000000000ab | wrong version (0b1111) |
      | 00000000-0001-7000-0000-0000000000ab | wrong variant (0b00)   |
      | 00000000-0001-7000-4000-0000000000ab | wrong variant (0b01)   |
      | 00000000-0001-7000-c000-0000000000ab | wrong variant (0b11)   |
