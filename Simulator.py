from typing_extensions import List
from BattleState import Schools
from typing import Any
from BattleState import Enemy, Player
from BattleState import BattleState, Spell
from BattleState import TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption
from typing import Tuple
from random import choice, randint, random

class Simulator():
    def __init__(self, roundCap = 20):
        self.roundCap = roundCap

    def runSimulations(self, currentState: BattleState) -> float:
        if not currentState.firstCastTeam:
            raise Exception("Simulation state has no first cast specified.")

        for round in range(self.roundCap):
            currentState, concluded = self.simulateLogicForRound(currentState)
            if concluded:   break
        
        return currentState.calculateValue()


    def simulateLogicForRound(self, state: BattleState) -> Tuple[BattleState, bool]: #Returns tuple of finished battlestate and a bool whether or not battle is concluded.
        playerHasFirstTurn: bool = state.firstCastTeam == 0
        turnList: List[Any] = \
            [state.player] + state.enemies \
            if playerHasFirstTurn else \
            state.enemies + [state.player]
        currentCaster: Enemy | Player
        for currentCaster in turnList:
            #End simulation if we can't choose any other cards.
            if len(currentCaster.availableSpells) == 1 and isinstance(currentCaster.availableSpells[0], PassOption):
                return(state, True)

            castableSpells: list[Spell] = [spell for spell in currentCaster.availableSpells if spell.pipCost <= currentCaster.totalPips]
            myTeam: list[Enemy] | list[Player] = \
                [currentCaster] if currentCaster is state.player else \
                state.enemies
            otherTeam: list[Enemy] | list[Player] = \
                state.enemies if currentCaster is state.player else \
                [state.player]
            cast: Spell = choice(castableSpells)
            castTargets = []
            #Decide cast target(s) for simulation based on spell chosen
            if (isinstance(cast, HealingSpell) or isinstance(cast, BladeSpell)): #Friendly spells
                castTargets = \
                    myTeam if cast.isAOE else \
                        (list(currentCaster) if cast.forcedSelfCast else \
                        list(choice(myTeam)))
            if (isinstance(cast, DamageSpell) or isinstance(cast, TrapSpell)): #Non friendly spells
                castTargets = \
                    otherTeam if cast.isAOE else \
                        list(choice(otherTeam))

            #Process targets
            for target in castTargets:
                if isinstance(cast, DamageSpell):
                    ## Apply caster damage stat sDamage and caster sAppliedMultiplier and target sResist for school of attack type
                    basePerceivedDamage = cast.accuracy * ((cast.minValue + cast.maxValue) / 2)
                    casterBlades: dict[Schools, List[BladeSpell]] = currentCaster.appliedBlades
                    targetTraps: dict[Schools, List[TrapSpell]] = target.appliedTraps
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
                    target.health = min(target.health, 0)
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
                    
            #Get rid of used cards for simulated player
            if currentCaster is state.player and not isinstance(cast, PassOption): #PVE enemies don't run out of spells, they're not consumed, only player spells are
                currentCaster.availableSpells.remove(cast)

            #Reward pips based on power pip chance
            if random()<= currentCaster.pPipChance:
                currentCaster.powerPips += 1
            else:
                currentCaster.normalPips += 1
            
        return (state, state.getBattleOver())