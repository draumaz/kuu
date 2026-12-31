// SPDX-License-Identifier: Apache-2.0
package dev.kuu.hostimage

fun main() {
    val hint = InitialHandshake()
    check(!hint.waiting(false, false, 0))
    check(hint.waiting(true, false, 100))
    check(!hint.waiting(true, true, 554)) // Duo optical handshake
    check(!hint.waiting(true, false, 700)) // A later disconnect is immediate.
    check(!hint.waiting(true, true, 800))
    check(!hint.waiting(false, false, 900))
    check(hint.waiting(true, false, 1000))
    check(hint.waiting(true, false, 2999))
    check(!hint.waiting(true, false, 3000))
    check(!hint.waiting(true, false, 3700))
    check(!hint.waiting(false, false, 3800))
    check(!hint.waiting(true, true, 3900)) // First sample already connected.
    check(!hint.waiting(true, false, 4000))
}
