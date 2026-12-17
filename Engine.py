from configparser import BasicInterpolation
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
        self.simulator = Simulator(14)
        self.explorationConstant = 3 ** 0.5
        self.debugging = getDebugSetting()
        self.nodeCount = 0 #Purely for stats

    def getUCTValue(self, parent: Node, child: Node) -> float:
        if child.n_visits == 0:
            return float('inf')
        exploitation = child.q_value / child.n_visits
        exploration = self.explorationConstant * (log(parent.n_visits) / child.n_visits) ** 0.5

        return exploitation + exploration
    
    def selectionPhase(self):
        node = self.root

        while True:
            # Never expand a completed battle.
            if node.isTerminal:
                return None

            if node.untriedActions:
                return node

            # Only descend into children that can still be explored.
            eligibleChildren = [
                child for child in node.children
                if not child.isTerminal
            ]

            if not eligibleChildren:
                return None

            node = max(
                eligibleChildren,
                key=lambda child: self.getUCTValue(node, child)
            )

    def expansionPhase(self, node: Node) -> Node | None:
        if not node.untriedActions:
            return None

        action = node.untriedActions.pop()
        clonedState = node.battleState.clone()
        clonedState, concluded = self.simulator.simulateLogicForRound(clonedState, action)

        child = Node(parent=node, state=clonedState)
        child.action = action
        child.isTerminal = concluded

        if concluded:
            child.untriedActions.clear()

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
player.health = 3491
player.school = Schools.BALANCE
player.maxHealth = 3672
player.sDamage[Schools.BALANCE] = 1.44
player.sDamage[Schools.FIRE] = 1.23
player.sDamage[Schools.ICE] = 1.08
player.sDamage[Schools.STORM] = 1.08
player.sDamage[Schools.MYTH] = 1.08
player.sDamage[Schools.LIFE] = 1.18
player.sDamage[Schools.DEATH] = 1.08
for schools in Schools:
    player.sResist[schools] = 1 - 0.13
player.pPipChance = 0.53
player.availableSpells = [
    BladeSpell("Blade Storm", Schools.BALANCE, 1.2, 1, 1, True),
    DamageSpell("Locus Swarm", Schools.BALANCE, 245, 305, 3, 0.85),
    DamageSpell("Spinning Scythe", Schools.BALANCE, 475, 475, 5, 0.85),
    DamageSpell("Power Nova", Schools.BALANCE, 665, 665, 7, 0.85, True),
    DamageSpell("Sandstorm", Schools.BALANCE, 255, 295, 4, 0.85, True),
    HealingSpell("Pixie", Schools.LIFE, 400, 400, 2, 1, False, True),
    HealingSpell("Satyr", Schools.LIFE, 860, 860, 4, 0.9),
    PassOption()
    ] 
player.powerPips = 1
player.normalPips = 2
enemy = Enemy("Gniss")
enemy.health = 800
enemy.maxHealth = 800
enemy.availableSpells = [
    BladeSpell("Myth Blade", Schools.MYTH, 1.35, 0, 1),
    TrapSpell("Myth Trap", Schools.MYTH, 1.4, 0, 1),
    DamageSpell("Blood Bat", Schools.MYTH, 70, 110, 1, 0.8),
    DamageSpell("Ghoul", Schools.DEATH, 160, 160, 2, 0.85),
    DamageSpell("Fire Elf", Schools.FIRE, 260, 260, 2, 0.75),
    DamageSpell("Storm Shark", Schools.STORM, 375, 435, 3, 0.7),
    PassOption()
    ]
enemy.normalPips = 2
enemy.school = Schools.MYTH
enemy.sResist[Schools.MYTH] = 0.4
enemy.sResist[Schools.STORM] = 1.3
rootState = BattleState(player=player, enemies=[enemy], round=0, firstCastTeam=0)
tree = MCTree(rootState)
print(tree.getBestChoice(timeOut=30).name)