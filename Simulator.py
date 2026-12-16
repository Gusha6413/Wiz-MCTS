from math import floor
from BattleState import BattleState
from BattleObjects import Schools, Enemy, Player, Spell, TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption, BattleParticipant
from random import choice, random, randint
from DebugHelper import printD, getDebugSetting

class Simulator():
    def __init__(self, roundCap = 14):
        self.debugging = getDebugSetting()
        self.roundCap = roundCap

    def processPipUsage(self, cast: Spell, caster: BattleParticipant) -> tuple[int, int]: #Returns (newNormalPips, newPowerPips)
        cost: int = cast.pipCost
        currentPowerPips = caster.powerPips
        currentNormalPips = caster.normalPips
        if cast.school == caster.school:
            totalPipsAfterCast = caster.totalPips - cost
            powerPipsRemaining = min(currentPowerPips, totalPipsAfterCast // 2)
            normalPipsRemaining = totalPipsAfterCast - (2 * powerPipsRemaining)
        else:
            totalPipsAfterCastMISMATCH = currentPowerPips + currentNormalPips - cost
            powerPipsRemaining = min(currentPowerPips, totalPipsAfterCastMISMATCH)
            normalPipsRemaining = totalPipsAfterCastMISMATCH - powerPipsRemaining
        return (normalPipsRemaining, powerPipsRemaining)


    def runSimulations(self, currentState: BattleState, forceSpell: Spell | None=None) -> float:
        for round in range(self.roundCap):
            currentState, concluded = self.simulateLogicForRound(currentState, forceSpell)
            
            forceSpell = None
            
            if concluded:
                break

        return currentState.calculateValue(currentState, self.roundCap)


    def simulateLogicForRound(self, state: BattleState, forceSpell: Spell | None) -> tuple[BattleState, bool]: #Returns tuple of finished battlestate and a bool whether or not battle is concluded.
        state.round += 1
        playerHasFirstTurn: bool = state.firstCastTeam == 0
        turnList: list[any] = \
            [state.player] + state.enemies \
            if playerHasFirstTurn else \
            state.enemies + [state.player]
        currentCaster: Enemy | Player
        for currentCaster in turnList:
            if currentCaster.health <= 0:
                continue
            castableSpells: list[Spell] = currentCaster.castableSpells\

            #End simulation if we can't choose any other cards.
            if len(currentCaster.availableSpells) == 1 and isinstance(currentCaster.availableSpells[0], PassOption):
                state.ranOutOfCards = True #For maximum punishment, we hate stalemates, !yuck!
                return(state, True)
            if len(castableSpells) == 0:
                raise Exception("Ensure that each battle participant has at least a PassOption spell in their deck.")
            isPlayer = currentCaster is state.player


            #Force cast initial spell
            if forceSpell is not None and isPlayer:
                if self.debugging:
                    printD(f"I am player and forced to cast {forceSpell.name} ({forceSpell}), my list of castable spells: {[spell.name for spell in castableSpells]}")
                cast: Spell = forceSpell
            else:
                cast: Spell = choice(castableSpells)
                if self.debugging:
                    printD(f"I am{' ' if isPlayer else ' not '}a player, I'm casting by choice \"{cast.name}\" ({cast})")
                    
            if not isinstance(cast, PassOption):
                if isPlayer:
                    friendlyTargets = (currentCaster,)
                    enemyTargets = state.enemies
                else:
                    friendlyTargets = state.enemies
                    enemyTargets = (state.player,)

                castTargets = []
                #Decide cast target(s) for simulation based on spell chosen
                if isinstance(cast, (HealingSpell, BladeSpell)):
                    if cast.isAOE:
                        castTargets = friendlyTargets
                    elif cast.forcedSelfCast:
                        castTargets = (currentCaster,)
                    else:
                        castTargets = (choice(friendlyTargets),)

                elif isinstance(cast, (DamageSpell, TrapSpell)):
                    if cast.isAOE:
                        castTargets = enemyTargets
                    else:
                        castTargets = (choice(enemyTargets),)

                #Process targets
                miss = random() > cast.accuracy
                for target in castTargets:
                    if miss:
                        break
                    
                    if isinstance(cast, PassOption):
                        continue
                    if isinstance(cast, DamageSpell):
                        basePerceivedDamage = randint(cast.minValue, cast.maxValue)
                        casterBlades: dict[Schools, list[BladeSpell]] = currentCaster.appliedBlades
                        targetTraps: dict[Schools, list[TrapSpell]] = target.appliedTraps
                        wardMultiplier = 1
                        for blade in casterBlades[cast.school.value]:
                            wardMultiplier *= blade.modifier

                        for blade in casterBlades[Schools.UNIVERSAL.value]:
                            wardMultiplier *= blade.modifier

                        casterBlades[cast.school.value].clear()
                        casterBlades[Schools.UNIVERSAL.value].clear()

                        for trap in targetTraps[cast.school.value]:
                            wardMultiplier *= trap.modifier

                        for trap in targetTraps[Schools.UNIVERSAL.value]:
                            wardMultiplier *= trap.modifier

                        targetTraps[cast.school.value].clear()
                        targetTraps[Schools.UNIVERSAL.value].clear()
                        scaledPerceivedDamage = basePerceivedDamage * target.sResist[cast.school.value] * currentCaster.sDamage[cast.school.value] * wardMultiplier
                        target.health -= scaledPerceivedDamage
                        target.health = max(target.health, 0)
        
                        continue
                    if isinstance(cast, HealingSpell):
                        target.health += randint(cast.minValue, cast.maxValue)
                        target.health = min(target.health, target.maxHealth)
                        continue
                    if isinstance(cast, TrapSpell):
                        target.appliedTraps[cast.school.value].append(cast)
                        continue
                    if isinstance(cast, BladeSpell):
                        target.appliedBlades[cast.school.value].append(cast)
                        continue
                        
                #Get rid of used cards for simulated player and get rid of pips
                if isPlayer: #PVE enemies don't run out of spells, they're not consumed, only player spells are
                    if self.debugging:
                        printD(f"removing spell {cast} from {[spell for spell in currentCaster.availableSpells]}")
                if not isinstance(cast, PassOption) and isPlayer:
                    currentCaster.availableSpells.remove(cast)
                if not miss:
                    newNormalPips, newPowerPips = self.processPipUsage(cast, currentCaster)
                    currentCaster.normalPips = newNormalPips
                    currentCaster.powerPips = newPowerPips

            #Reward pips based on power pip chance
            if random() <= currentCaster.pPipChance:
                currentCaster.powerPips += 1
            else:
                currentCaster.normalPips += 1

            if state.getBattleOver():
                return (state, True)
        return (state, state.getBattleOver())