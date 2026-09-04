#This is a very simple scramble algorithm
#The scrambles generated here are not WCA approved

import random

MOVES = ["U", "R", "L", "B", "F", "D"]

MOVE_DEPTH = 15

def applyModifier(move):
	modifiers = [f"{move}", f"{move}2", f"{move}'"]
	moveWithModifier = modifiers[random.randint(0, len(modifiers)-1)]
	return moveWithModifier

def generateScramble(depth):
	scramble = []
	previousMove = ""
	for i in range(depth):

		movePool = MOVES.copy()

		if previousMove in movePool:
			movePool.remove(previousMove)

		newMove = movePool[random.randint(0, len(movePool)-1)]
		previousMove = newMove
		moveWithModifier = applyModifier(newMove)
		scramble.append(moveWithModifier)

	return scramble







if __name__ == "__main__":
	print(generateScramble(MOVE_DEPTH))