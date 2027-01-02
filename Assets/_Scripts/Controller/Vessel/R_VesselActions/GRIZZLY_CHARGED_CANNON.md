# Grizzly — Charged Cannon (Fire, X / Q)

> **Input moved 2026-10-02:** both triggers are the Grizzly's bombs (the bomb pump then, the
> **trigger bombs** since 2026-10-08 — `GRIZZLY_TRIGGER_BOMBS.md`, which reuse this gesture
> per trigger with pressure in place of hold time), so Fire is on the pad's X (keyboard Q)
> and the weapon cycle on Y (keyboard F; RB / E until 2026-10-27). The gesture below is unchanged — it only changed
> buttons.

Design source: `ClassGrizzly.md` (07/16/2026 design pass). Element link: **Space**.

## The gesture (fly-by-wire)

One input, four meanings, driven by a per-vessel state machine in
`GrizzlyChargedShotActionExecutor`:

| State | Pull (press) | Release |
|---|---|---|
| Idle | start charging | — |
| Charging | — | fire (charge spent = blast size) |
| InFlight | **freeze** the shell in place | — |
| Frozen | — | **detonate** it where it hangs |

The shell is a BOMB: it is fired with `stopOnFirstPrismImpact: true`, and a natural
impact detonates it where it lands (`HandleFlightEnded` → `SpawnBlast`, the same
charge-scaled AOE the manual path uses — spawned directly rather than through the
detonator, whose delayed `ReturnToFactory` would double-return the pooled shell).
Expiry without impact just ends the flight. The state machine returns to Idle either
way. Stale-shell races are guarded with `Projectile.FlightGeneration` snapshots.

Without the stop flag the shell PIERCES every prism and never explodes on impact —
the only blast is the manual freeze→release, which the 400 u/s shell has carried out
of self-launch range long before a human can press it. That was the "explosion gives
no boost" bug: the impulse effect was wired correctly and physically unreachable.

**Never** use `Gun.StopProjectile()` for the freeze — it silently despawns (this was
the restoration branch's tap-race bug). The freeze is `Projectile.Freeze()`
(engine addition): cancels the move loop, keeps the shell alive, rendered, and
detonatable, zeroes `Velocity`.

## Economy (Energy pool)

The cannon spends Energy (index 0). (Index 1, Ammo, belongs to the trigger bombs.) Holding the trigger builds energy
(`ChargePerSecond`); release spends the entire accumulated charge — the charge IS
the cost. Dig In (Button1) accelerates regeneration; Rush (Button2) spends from
the same pool.

## Self-propulsion (no knockback on other vessels)

**Since 2026-10-10 a Grizzly blast moves only the Grizzly that fired it.** It used to
shove every vessel in its radius, and Garrett retired that with every other non-petal PvP
effect: the only thing one pilot may do to another is take their petals, as a scored hit
(`Docs/claude/IMPACT_EFFECTS_AND_AUDIO.md` § "PvP is petals only"). So an opponent
caught in the blast loses petals and the Grizzly scores: `VesselCombatHitByGrizzlyBlast`
(a `VesselCombatHitByExplosionEffectSO`, class `MissileBlast`, 20 points = 2 petals per
element ejected along the blast, 0.5 s per-victim latch) sits in
`GrizzlyExplosionImpactorDataContainer` next to the impulse effect. It admits through
`CombatHitDrain.TryAdmit` under the `Explosion` ward, so a warded pilot is neither scored on
nor robbed. `VesselImpulseByExplosionEffectSO` (the same container) is self-launch only:

- Detonations pass `AffectSelfOverride = true`, so the shooter's own vessel is a
  valid impact pair — riding your own shockwave is the class's movement identity.
- Impulse = `AOEExplosion.Impulse.Along(dir from blast center)`, applied via
  `VesselTransformer.ModifyVelocity` (cosine ease-out, ~1s).
- A dug-in Grizzly is blasted OUT of turret stance (`SetTranslationRestricted(false)`
  — routed through the controller so the netvar stays in sync).
- Multi-collider hulls are latched per (explosion, vessel) so they aren't impulsed
  once per collider. The latch is private — VesselCombatHitLatch belongs to the
  scoreboard and must not be consumed here.

## Space element

- Quantitative: none since 2026-12-11. The cannon has had no button since the bombs took the
  triggers, so its Space scaling (explosion size x0.5..x2.5) moved to the trigger bombs' throw
  (`GrizzlyTriggerBombConfigSO.throwReach`, GRIZZLY_TRIGGER_BOMBS.md).
- (Since 2026-12-30 the Grizzly's Space level 5 is **Wide Pop**, on the trigger bombs: `GRIZZLY_TRIGGER_BOMBS.md`.
  The line below describes the retired cannon's old gate, which no player can reach.)
- Level 5 — "Safe Detonation": same-domain vessels are spared by the impulse
  effect and direct damage spares own-domain prisms — but the SHOOTER is always
  hit, so friendly-fire-off never kills self-launch.

## Leak guards

A frozen shell is force-resolved (silent `ReturnToFactory`) on: turn end,
executor disable, and re-`Initialize`. Detonation only happens from the player's
explicit Frozen→release.
