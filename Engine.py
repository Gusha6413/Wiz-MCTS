from typing import Any
from math import log
from time import time
from operator import itemgetter
from copy import copy
from BattleState import BattleState
from Simulator import Simulator
from BattleObjects import Player, Enemy, TrapSpell, BladeSpell, DamageSpell, HealingSpell, PassOption, Schools
from DebugHelper import printD, getDebugSetting


class SimHelper():
    @staticmethod
    def getSimValue(simulator: Simulator, state: BattleState, forceSpell):
        return simulator.runSimulations(state, forceSpell)

    @staticmethod
    def runIterations(simulator: Simulator, state: BattleState, forceSpell, iterations=800):
        valueSum = 0
        for i in range(iterations):
            copiedState: BattleState = state.clone()
            valueSum += SimHelper.getSimValue(simulator, copiedState, forceSpell)
        return valueSum / iterations

class Node():
    def __init__(self, parent:Node, state:BattleState):
        self.n_visits = 0
        self.q_value = 0
        self.parent = parent
        self.children: set[Node] = set()
        self.battleState = state
        self.untriedActions = copy(state.player.castableSpells)
        self.action = None #The action that was done at this step in the BattleState
        self.uct = None
        self.isTerminal = False

    def updateAndBackpropogate(self, valueIncrease):
        updatingNode: Node = self
        while updatingNode is not None:
            updatingNode.n_visits += 1
            updatingNode.q_value += valueIncrease
            updatingNode = updatingNode.parent

class MCTree():
    def __init__(self, rootState: BattleState):
        self.root = Node(None, rootState)
        self.simulator = Simulator(7)
        self.explorationConstant = 2 ** 0.5
        self.debugging = getDebugSetting()
        self.nodeCount = 0 #Purely for stats

    def getUCTValue(self, parent: Node, child: Node) -> float:
        if child.n_visits == 0:
            return float('inf')
        exploitation = child.q_value / child.n_visits
        exploration = self.explorationConstant * (log(parent.n_visits) / child.n_visits) ** 0.5

        return exploitation + exploration
    
    def selectionPhase(self) -> Node | None:
        node = self.root
        while True:
            if len(node.untriedActions) != 0:
                return node
            if not node.children:
                return None

            node = max(node.children, key=lambda child: self.getUCTValue(node, child))

    def expansionPhase(self, node: Node) -> Node | None:
        if not node.untriedActions:
            return None

        action = node.untriedActions.pop()
        clonedState = node.battleState.clone()
        clonedState, concluded = self.simulator.simulateLogicForRound(clonedState, action)

        child = Node(parent=node, state=clonedState)
        child.action = action
        child.isTerminal = concluded

        node.children.add(child)
        self.nodeCount += 1
        if self.debugging:
            printD(f"Adding node #{self.nodeCount} to tree")

        return child
    
    def rolloutAndBackpropPhases(self, child: Node):
        if child.isTerminal:
            actionValue = child.battleState.calculateValue(
                child.battleState,
                self.simulator.roundCap
            )
        else:
            actionValue = SimHelper.runIterations(
                simulator=self.simulator,
                state=child.battleState,
                forceSpell=None
            )

        child.updateAndBackpropogate(actionValue)
            

    def getBestChoice(self, timeOut=10):
        start = time()
        while (time() - start) <= timeOut:
            selection = self.selectionPhase()
            if selection is None:
                break

            child = self.expansionPhase(selection)
            if child is None:
                continue

            self.rolloutAndBackpropPhases(child)

        bestChild = max(
            self.root.children,
            key=lambda child: child.n_visits
        )

        print("\nCHOICE STATS")

        for child in sorted(
            self.root.children,
            key=lambda c: c.q_value / c.n_visits,
            reverse=True
        ):
            print(
                f"{child.action.name:20} | "
                f"Visits: {child.n_visits:5} | "
                f"Average Value: {child.q_value / child.n_visits:.3f}"
            )

        return bestChild.action


player = Player()
player.health = 500
player.school = Schools.DEATH
player.maxHealth = 1171
player.sDamage[Schools.DEATH] = 1
player.pPipChance = 0.9
player.availableSpells = [
    BladeSpell("Death Blade", Schools.DEATH, 1.35, 0, 1),
    DamageSpell("Banshee", Schools.DEATH, 245, 305, 3, 0.85),
    DamageSpell("Vampire", Schools.DEATH, 335, 335, 4, 1),
    HealingSpell("Heal of some sort", Schools.LIFE, 400, 400, 2, 1),
    TrapSpell("Death Trap", Schools.DEATH, 1.3, 0, 1),
    DamageSpell("Mega Vampire", Schools.DEATH, 550, 550, 4, 1),
    PassOption()
    ] 
player.powerPips = 0
player.normalPips = 4
enemy = Enemy("Baron Greebly")
enemy.health = enemy.maxHealth = 600
enemy.availableSpells = [
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    DamageSpell("Random Damage", Schools.ICE, 500, 500, 3, 1),
    PassOption()
    ]
enemy.normalPips = 3
enemy.school = Schools.ICE
rootState = BattleState(player=player, enemies=[enemy], round=0, firstCastTeam=0)
tree = MCTree(rootState)
print(tree.getBestChoice(timeOut=15).name)