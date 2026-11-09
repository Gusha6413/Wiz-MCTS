#!/usr/bin/env python3
"""
Wizard101 combat log analyzer
-----------------------------
Parses a Wizard101 client log into a structured JSON report.

Usage:
    python wiz101_analyzer.py "Wizard101.log"
    python wiz101_analyzer.py "Wizard101.log" -o battle_report.json

Uses only the Python standard library. It does not modify the source log.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

TIMESTAMP = re.compile(r"^(?P<date>\d{2}/\d{2}/\d{2}) (?P<time>\d{2}:\d{2}:\d{2})")
PARTICIPANT = re.compile(
    r"Participant:\s*ID\s+(?P<id>\d+),\s*Team\s+(?P<team>\d+),"
    r"\s*Health\s+(?P<health>\d+)\s+Pips\s+(?P<pips>\d+)\s+PPips\s+(?P<ppips>\d+)"
)
ROUND = re.compile(
    r"ResolveCombatRound\.\s+Duel ID:(?P<duel>\d+)\s+Round:(?P<round>\d+)"
    r"\s+Caster:(?P<caster>\d+)\s+Spell:(?P<spell>.+?)\s*$"
)
DAMAGE = re.compile(
    r"ProcessDamageEffect:\s*OldHP:\s*(?P<old>\d+),\s*Delta:\s*(?P<delta>-?\d+),"
    r"\s*NewHP:\s*(?P<new>\d+)"
)
HEALTH = re.compile(
    r"ClientHealthMeter::UpdateHealth\(\s*(?P<current>\d+)\s*/\s*(?P<maximum>\d+)\s*\)"
)
OWNER = re.compile(
    r"OwnerID:(?P<owner>\d+)\s+\[templateID:(?P<template>\d+)\s+Debug Name:(?P<name>[^\]]+)"
)
NAME = re.compile(r"CombatantDataControl(?:Small)?,\s*name:(?P<name>.+?)\s*$")
EFFECT = re.compile(
    r"Effect:(?P<effect>\w+)\s+(?:Charm:(?P<charm>Yes|No)\s+)?Param:(?P<param>-?\d+(?:\.\d+)?)"
)
CAST = re.compile(r"Participant \(sc (?P<sc>\d+)\) cast spell (?P<spell>.+?)\s*$")
PIPS = re.compile(
    r"Processing spell pips - ID\((?P<id>\d+)\).*?curPips\((?P<pips>\d+)\)"
    r"\s+curPowerPips\((?P<ppips>\d+)\)"
)
STAT_REBALANCE = re.compile(
    r"StatRebalance\.\s+(?:(?P<kind>Caster|Target)\s+)?SC\[(?P<sc>\d+)\]"
    r".*?(?:sDamage|funcResist)\[(?P<value>-?\d+(?:\.\d+)?)\]"
    r".*?sAppliedMultiplier\s*=\s*(?P<mult>-?\d+(?:\.\d+)?)"
)
TARGET_EFFECT = re.compile(
    r"EffectTargetPairList::ProcessTargets\.\s*Caster:(?P<caster>\d+)"
    r"\s+Target:(?P<target>\d+)\s+Effect:(?P<effect>\w+)\s+Param:(?P<param>-?\d+(?:\.\d+)?)"
)
MSG_STATS = re.compile(r"MSG_CombatStats\((?P<name>[^)]+)\)")
TEMPLATE_TEXT = re.compile(r"Debug Name:(?P<name>[^]\r\n]+)")
OWNER_TEXT = re.compile(r"OwnerID:(?P<owner>\d+)")
TEMPLATE_ID_TEXT = re.compile(r"templateID:(?P<template>\d+)")
DUEL_ID_TEXT = re.compile(r"Duel ID:(?P<id>\d+)")
MISSED = re.compile(r"Participant \(id (?P<id>\d+)\) missed")
PASSED = re.compile(r"Participant \(sc (?P<id>\d+)\) chose to pass")


def parse_log(path: Path) -> dict[str, Any]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()

    report: dict[str, Any] = {
        "source_file": path.name,
        "line_count": len(lines),
        "player": {"damage_events": []},
        "combatants": {},
        "duel_snapshots": [],
        "round_actions": [],
        "spell_casts": [],
        "misses": [],
        "passes": [],
        "health_updates": [],
        "damage_events": [],
        "effects": [],
        "damage_calculations": [],
        "combat_stat_messages": [],
        "asset_identifiers": [],
        "interesting_lines": [],
        "event_counts": {},
        "notes": [
            "Team numbers and SC (seat/caster) values are preserved as logged; the script does not assume which team is the player.",
            "Health-meter updates are not automatically assigned to a combatant because the log line itself may omit the target ID.",
            "Effect Param values are raw game-log values, not automatically converted to percentages.",
            "A missing enemy health change does not mean the enemy took no damage; this client log may omit or represent it elsewhere."
        ],
    }

    combatants: dict[str, dict[str, Any]] = report["combatants"]
    current_snapshot: dict[str, Any] | None = None
    counts: Counter[str] = Counter()
    last_round: dict[str, Any] | None = None

    def stamp(line: str) -> str | None:
        m = TIMESTAMP.match(line)
        return f"{m.group('date')} {m.group('time')}" if m else None

    def remember_interesting(i: int, line: str, category: str) -> None:
        report["interesting_lines"].append({
            "line": i, "timestamp": stamp(line), "category": category,
            "text": line.strip()
        })

    for i, line in enumerate(lines, start=1):
        ts = stamp(line)

        if "---BEGIN DEBUGDUMPDUEL---" in line:
            current_snapshot = {"timestamp": ts, "line": i, "participants": []}
            continue
        if "---END DEBUGDUMPDUEL---" in line:
            if current_snapshot is not None:
                report["duel_snapshots"].append(current_snapshot)
                counts["duel_snapshots"] += 1
                current_snapshot = None
            continue

        if current_snapshot is not None:
            m = PARTICIPANT.search(line)
            if m:
                participant = {
                    "id": m.group("id"),
                    "team": int(m.group("team")),
                    "health": int(m.group("health")),
                    "pips": int(m.group("pips")),
                    "power_pips": int(m.group("ppips")),
                    "line": i,
                }
                current_snapshot["participants"].append(participant)
                c = combatants.setdefault(participant["id"], {"id": participant["id"]})
                c["last_snapshot"] = {k: participant[k] for k in ("team", "health", "pips", "power_pips")}
                c.setdefault("snapshots", []).append({"timestamp": ts, **participant})
                counts["participants"] += 1

        m = ROUND.search(line)
        if m:
            event = {
                "timestamp": ts, "line": i, "duel_id": m.group("duel"),
                "round": int(m.group("round")), "caster_sc": int(m.group("caster")),
                "spell": m.group("spell").strip()
            }
            report["round_actions"].append(event)
            last_round = event
            counts["round_actions"] += 1
            remember_interesting(i, line, "round_action")

        m = CAST.search(line)
        if m:
            event = {"timestamp": ts, "line": i, "caster_sc": int(m.group("sc")), "spell": m.group("spell")}
            report["spell_casts"].append(event)
            counts["spell_casts"] += 1

        m = PIPS.search(line)
        if m:
            report.setdefault("pip_observations", []).append({
                "timestamp": ts, "line": i, "combatant_id": m.group("id"),
                "pips_before_or_at_cast": int(m.group("pips")),
                "power_pips_before_or_at_cast": int(m.group("ppips"))
            })
            counts["pip_observations"] += 1

        m = MISSED.search(line)
        if m:
            report["misses"].append({"timestamp": ts, "line": i, "participant_id": m.group("id")})
            counts["misses"] += 1

        m = PASSED.search(line)
        if m:
            report["passes"].append({"timestamp": ts, "line": i, "participant_sc": int(m.group("id"))})
            counts["passes"] += 1

        m = DAMAGE.search(line)
        if m:
            event = {
                "timestamp": ts, "line": i, "old_health": int(m.group("old")),
                "delta": int(m.group("delta")), "new_health": int(m.group("new")),
                "observed_damage": max(0, -int(m.group("delta")))
            }
            report["damage_events"].append(event)
            report["player"]["damage_events"].append(event)
            counts["damage_events"] += 1
            remember_interesting(i, line, "damage")

        m = HEALTH.search(line)
        if m:
            event = {
                "timestamp": ts, "line": i, "current_health": int(m.group("current")),
                "maximum_health": int(m.group("maximum"))
            }
            report["health_updates"].append(event)
            counts["health_updates"] += 1

        m = STAT_REBALANCE.search(line)
        if m:
            event = {
                "timestamp": ts, "line": i, "subject": m.group("kind") or "unspecified",
                "sc": int(m.group("sc")), "raw_stat_value": float(m.group("value")),
                "applied_multiplier": float(m.group("mult")),
                "raw_text": line.strip()
            }
            report["damage_calculations"].append(event)
            counts["damage_calculations"] += 1
            remember_interesting(i, line, "stat_rebalance")

        m = TARGET_EFFECT.search(line)
        if m:
            event = {
                "timestamp": ts, "line": i, "caster_sc": int(m.group("caster")),
                "target_sc": int(m.group("target")), "effect": m.group("effect"),
                "parameter": float(m.group("param")), "raw_text": line.strip()
            }
            report["effects"].append(event)
            counts["effects"] += 1
            remember_interesting(i, line, "effect")

        if "CombatParticipant::AddHangingEffect" in line or "CombatParticipant::AddAuraEffect" in line:
            em = EFFECT.search(line)
            if em:
                event = {
                    "timestamp": ts, "line": i, "effect": em.group("effect"),
                    "parameter": float(em.group("param")),
                    "charm": em.group("charm") == "Yes" if em.group("charm") else None,
                    "raw_text": line.strip()
                }
                report["effects"].append(event)
                counts["effects"] += 1
                remember_interesting(i, line, "hanging_or_aura_effect")

        m = MSG_STATS.search(line)
        if m:
            report["combat_stat_messages"].append({
                "timestamp": ts, "line": i, "subject": m.group("name")
            })
            counts["combat_stat_messages"] += 1

        # Entity/asset identity. OwnerID is a game-world object ID, not necessarily
        # the participant ID used in the duel snapshot.
        if "OwnerID:" in line and ("templateID:" in line or "Debug Name:" in line):
            om, tm, nm = OWNER_TEXT.search(line), TEMPLATE_ID_TEXT.search(line), TEMPLATE_TEXT.search(line)
            if om:
                owner = om.group("owner")
                c = combatants.setdefault(owner, {"id": owner})
                asset = {
                    "timestamp": ts, "line": i,
                    "owner_id": owner,
                    "template_id": tm.group("template") if tm else None,
                    "debug_name": nm.group("name").strip() if nm else None
                }
                if asset not in c.setdefault("asset_identifiers", []):
                    c["asset_identifiers"].append(asset)
                if asset not in report["asset_identifiers"]:
                    report["asset_identifiers"].append(asset)
                counts["asset_identifiers"] += 1

        m = NAME.search(line)
        if m:
            report.setdefault("display_names", []).append({
                "timestamp": ts, "line": i, "name": m.group("name").strip(),
                "source": "CombatantDataControl"
            })
            counts["display_names"] += 1

        if "ProcessDamageEffect:" in line and (
            "Our client is getting hurt" in line or "Updating health globe" in line
        ):
            remember_interesting(i, line, "player_damage_context")

        if any(token in line for token in (
            "Effect:kDamage", "Effect:kModifyIncomingDamage",
            "Effect:kModifyOutgoingDamage", "funcResist", "sDamageIntersection",
            "CanCastSpell", "Participant (sc", "CombatantDataControl"
        )):
            # Keep a searchable subset of raw lines that are likely to reveal mechanics.
            if len(report["interesting_lines"]) < 5000:
                remember_interesting(i, line, "combat_detail")

    # The local player ID can often be inferred from the explicit "Load Player" line.
    for i, line in enumerate(lines, start=1):
        if "Load Player:" in line:
            m = re.search(r"Load Player:\s*#(\d+)", line)
            if m:
                report["player"]["combatant_id"] = m.group(1)
                report["player"]["load_player_line"] = i
                break

    report["event_counts"] = dict(counts)
    report["summary"] = {
        "snapshots_found": len(report["duel_snapshots"]),
        "round_actions_found": len(report["round_actions"]),
        "damage_events_found": len(report["damage_events"]),
        "health_meter_updates_found": len(report["health_updates"]),
        "combatants_with_snapshot_data": sum(bool(c.get("snapshots")) for c in combatants.values()),
        "distinct_asset_owner_ids": len({x["owner_id"] for x in report["asset_identifiers"]}),
        "effects_found": len(report["effects"]),
    }

    # Latest snapshot is usually the best compact view of the battle at log end.
    if report["duel_snapshots"]:
        report["latest_duel_snapshot"] = report["duel_snapshots"][-1]

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Wizard101 combat information from a client log.")
    parser.add_argument("logfile", type=Path, help="Path to Wizard101 log file")
    parser.add_argument("-o", "--output", type=Path, help="Output JSON path (default: <logfile>_analysis.json)")
    args = parser.parse_args()

    if not args.logfile.is_file():
        parser.error(f"File not found: {args.logfile}")

    report = parse_log(args.logfile)
    output = args.output or args.logfile.with_name(args.logfile.stem + "_analysis.json")
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Analyzed: {args.logfile}")
    print(f"Lines: {report['line_count']}")
    print("Summary:")
    for key, value in report["summary"].items():
        print(f"  {key.replace('_', ' ')}: {value}")
    print(f"JSON report written to: {output}")


if __name__ == "__main__":
    main()
