from math import floor
from BattleState import BattleState
from BattleObjects import Schools, Enemy, Player, Spell, TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption, BattleParticipant
from random import choice, random
from DebugHelper import printD

class Simulator():
    def __init__(self, roundCap = 7):
        self.roundCap = roundCap

    def processPipUsage(self, cast: Spell, caster: BattleParticipant) -> tuple[int, int]: #Returns (newNormalPips, newPowerPips)
        cost: int = cast.pipCost
        currentPowerPips = caster.powerPips
        currentNormalPips = caster.normalPips
        if cast.school == caster.school:
            powerPipUsed = min(currentPowerPips, floor(cost / 2) + max(0, (cost%2) - cost))
            powerPipRemaining = currentPowerPips - powerPipUsed
            normalPipRemaining = currentNormalPips - max(0, cost - (2 * powerPipUsed))
        else:
            normalPipUsed = min(currentNormalPips, cost)
            normalPipRemaining = currentNormalPips - normalPipUsed
            powerPipRemaining = currentPowerPips - max(0, cost-currentNormalPips)
        return (normalPipRemaining, powerPipRemaining)

    def runSimulations(self, currentState: BattleState, forceSpellIndex: int | None=None) -> float:
        for round in range(self.roundCap):
            currentState, concluded = self.simulateLogicForRound(currentState, forceSpellIndex)
            if concluded:
                break

        return currentState.calculateValue(currentState)#, self.roundCap)


    def simulateLogicForRound(self, state: BattleState, forceSpellIndex: int | None) -> tuple[BattleState, bool]: #Returns tuple of finished battlestate and a bool whether or not battle is concluded.
        state.round += 1
        playerHasFirstTurn: bool = state.firstCastTeam == 0
        turnList: list[any] = \
            [state.player] + state.enemies \
            if playerHasFirstTurn else \
            state.enemies + [state.player]
        currentCaster: Enemy | Player
        for currentCaster in turnList:
            castableSpells: list[Spell] = currentCaster.castableSpells
             #End simulation if we can't choose any other cards.

            if len(currentCaster.availableSpells) == 1 and isinstance(currentCaster.availableSpells[0], PassOption):
                return(state, True)
            if len(castableSpells) == 0:
                raise Exception("Ensure that each battle participant has at least a PassOption spell in their deck.")
            myTeam: list[Enemy] | list[Player] = \
                [currentCaster] if currentCaster is state.player else \
                state.enemies
            otherTeam: list[Enemy] | list[Player] = \
                state.enemies if currentCaster is state.player else \
                [state.player]

            #Force cast initial spell
            if forceSpellIndex is not None and state.round == 1 and currentCaster is state.player:
                printD(f"I am player and forced to cast {castableSpells[forceSpellIndex].name}, my list of castable spells: {[spell.name for spell in castableSpells]}")
                cast: Spell = castableSpells[forceSpellIndex]
            else:
                printD(state.round)
                cast: Spell = choice(castableSpells)
            castTargets = []
            #Decide cast target(s) for simulation based on spell chosen
            if (isinstance(cast, HealingSpell) or isinstance(cast, BladeSpell)): #Friendly spells
                castTargets: list[Enemy | Player] | list[Enemy] | list[Player] = \
                    myTeam if cast.isAOE else \
                        ([currentCaster] if cast.forcedSelfCast else \
                        [choice(myTeam)])
            if (isinstance(cast, DamageSpell) or isinstance(cast, TrapSpell)): #Non friendly spells
                castTargets = \
                    otherTeam if cast.isAOE else \
                        [choice(otherTeam)]

            #Process targets
            for target in castTargets:
                if isinstance(cast, DamageSpell):
                    ## Apply caster damage stat sDamage and caster sAppliedMultiplier and target sResist for school of attack type
                    basePerceivedDamage = cast.accuracy * ((cast.minValue + cast.maxValue) / 2)
                    casterBlades: dict[Schools, list[BladeSpell]] = currentCaster.appliedBlades
                    targetTraps: dict[Schools, list[TrapSpell]] = target.appliedTraps
                    wardMultiplier = 1
                    for schoolSpecificBlade in casterBlades[cast.school.value]:
                        schoolSpecificBlade: BladeSpell
                        wardMultiplier *= schoolSpecificBlade.modifier
                        casterBlades[cast.school.value].remove(schoolSpecificBlade)
                    for univeralBlade in casterBlades[Schools.UNIVERSAL.value]:
                        univeralBlade: BladeSpell
                        wardMultiplier *= univeralBlade.modifier
                        casterBlades[Schools.UNIVERSAL.value].remove(univeralBlade)
                    for schoolSpecificTrap in targetTraps[cast.school.value]:
                        schoolSpecificTrap: TrapSpell
                        wardMultiplier *= schoolSpecificTrap.modifier
                        targetTraps[cast.school.value].remove(schoolSpecificTrap)
                    for univeralTrap in targetTraps[Schools.UNIVERSAL.value]:
                        universalTrap: BladeSpell
                        wardMultiplier *= universalTrap.modifier
                        targetTraps[Schools.UNIVERSAL.value].remove(univeralTrap)
                    scaledPerceivedDamage = basePerceivedDamage * target.sResist[cast.school.value] * currentCaster.sDamage[cast.school.value] * wardMultiplier
                    target.health -= scaledPerceivedDamage
                    target.health = max(target.health, 0)
    
                    continue
                if isinstance(cast, HealingSpell):
                    target.health += cast.accuracy * ((cast.minValue + cast.maxValue) / 2)
                    target.health = min(target.health, target.maxHealth)
                    continue
                if isinstance(cast, TrapSpell):
                    target.appliedTraps[cast.school.value].append(cast)
                    continue
                if isinstance(cast, BladeSpell):
                    target.appliedBlades[cast.school.value].append(cast)
                    continue
                if isinstance(cast, PassOption):
                    continue
                    
            #Get rid of used cards for simulated player and get rid of pips
            if currentCaster is state.player and not isinstance(cast, PassOption): #PVE enemies don't run out of spells, they're not consumed, only player spells are
                printD(f"removing spell {cast} from {[spell for spell in currentCaster.availableSpells]}")
                currentCaster.availableSpells.remove(cast)
                
                newNormalPips, newPowerPips = self.processPipUsage(cast, currentCaster)
                currentCaster.normalPips = newNormalPips
                currentCaster.powerPips = newPowerPips

            #Reward pips based on power pip chance
            if random() <= currentCaster.pPipChance:
                currentCaster.powerPips += 1
            else:
                currentCaster.normalPips += 1
        return (state, state.getBattleOver())