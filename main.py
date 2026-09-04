import sys
import time
import requests
import psycopg
from enum import Enum

from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

import scrambleGenerator


class TimerState(Enum):
	READY = 0
	RUNNING = 1
	STOPPED = 2
	UPLOADING = 3

class CategoryState(Enum):
	TWO_BY_TWO = 0
	TWO_BY_TWO_BLD = 1
	THREE_BY_THREE = 2
	THREE_BY_THREE_BLD = 3
	FOUR_BY_FOUR = 4
	FOUR_BY_FOUR_BLD = 5

class SpeedcubeTimer(QWidget):
	def __init__(self):
		super().__init__()
		self.setWindowTitle("Barker Timer")
		self.resize(1000, 700)
		self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
		self.setFocus()
		self.enumDict = {
			TimerState.READY: "Ready",
			TimerState.RUNNING: "Running",
			TimerState.STOPPED: "Stopped",
			TimerState.UPLOADING: "Uploading",

			CategoryState.THREE_BY_THREE: "3x3",
			CategoryState.THREE_BY_THREE_BLD: "3x3 Blindfolded",
			CategoryState.FOUR_BY_FOUR: "4x4",
			CategoryState.FOUR_BY_FOUR_BLD: "4x4 Blindfolded",
			CategoryState.TWO_BY_TWO: "2x2",
			CategoryState.TWO_BY_TWO_BLD: "2x2 Blindfolded"
		}
		self.spaceHeld = False
		self.startTime = 0
		self.solveTime = 0
		self.timerDigits = {
		"hours": "0",
		"minutes": "0",
		"seconds": "0",
		"milliseconds": "000"
		}
		self.category = CategoryState.THREE_BY_THREE

		self.setupUI()
		self.setupTimer()


	def setupUI(self):
		self.font = QFont("Consolas")
		self.font.setPointSize(48)

		self.layout = QVBoxLayout()
		self.setLayout(self.layout)

		self.label_category = QLabel(self.enumDict[self.category])
		self.label_scramble = QLabel("Scramble placeholder")
		self.label_timer = QLabel("00")
		self.label_state = QLabel("")

		self.labelOptions = {
			self.label_category: {"font": "Comic Sans MS", "size": 24, "alignment": Qt.AlignmentFlag.AlignCenter},
			self.label_scramble: {"font": "Comic Sans MS", "size": 24, "alignment": Qt.AlignmentFlag.AlignCenter},
			self.label_timer: {"font": "Consolas", "size": 58, "alignment": Qt.AlignmentFlag.AlignCenter},
			self.label_state: {"font": "Comic Sans MS", "size": 24, "alignment": Qt.AlignmentFlag.AlignCenter}
		}

		for label in self.labelOptions:
			font = QFont(self.labelOptions[label]["font"])
			font.setPointSize(self.labelOptions[label]["size"])
			label.setFont(font)
			label.setAlignment(self.labelOptions[label]["alignment"])


		self.label_timer.setFont(self.font)

		self.layout.addWidget(self.label_category)
		self.layout.addWidget(self.label_scramble)
		self.layout.addWidget(self.label_timer)
		self.layout.addWidget(self.label_state)


		self.updateState(TimerState.READY)

	def setupTimer(self):
		self.timer = QTimer()
		self.timer.setInterval(25)
		self.timer.timeout.connect(self.updateTimer)
		self.timer.start()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
			if self.state == TimerState.RUNNING:
				self.stopTimer()
			else:
				self.spaceHeld = True

	def keyReleaseEvent(self, event):
		if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
			if self.spaceHeld:
				if self.state == TimerState.STOPPED:
					self.updateState(TimerState.READY)
				else:
					self.startTimer()
				self.spaceHeld = False

	def startTimer(self):
		self.updateState(TimerState.RUNNING)
		self.startTime = time.perf_counter()


	def stopTimer(self):
		self.updateState(TimerState.UPLOADING)
		self.uploadSolve()
		self.updateState(TimerState.STOPPED)

	def updateTimer(self):
		if self.state == TimerState.RUNNING:
			self.solveTime = time.perf_counter() - self.startTime
			self.setTimerDisplay()
			

	def updateState(self, state):
		self.state = state
		self.label_state.setText(self.enumDict[self.state])

		if self.state == TimerState.READY:
			scramble = scrambleGenerator.generateScramble(15)
			self.scrambleText = ""
			for letter in scramble:
				self.scrambleText = f"{self.scrambleText} {letter}"
			self.label_scramble.setText(self.scrambleText)


	def uploadSolve(self):
		self.solveTime = round(self.solveTime, 3)
		response = requests.post("https://api.levibarker.dev/solves", json={
			"time": self.solveTime,
			"category": self.enumDict[self.category],
			"scramble": self.scrambleText,
			})
		print(response.status_code)
		print(response.text)

	def setTimerDisplay(self):
		#
		self.solveDisplay = self.solveTime
		self.solveDisplay = round(self.solveDisplay, 3)

		#Ensure millisconds is always 3 digits
		self.timerDigits["seconds"] = str(int(self.solveDisplay) % 60)
		self.timerDigits["minutes"] = str(int(self.solveDisplay/60)%60)
		self.timerDigits["hours"] = str(int(int(self.solveDisplay/60)/60))
		self.timerDigits["milliseconds"] = str(round(self.solveDisplay % 1, 3)).split(".")[1]

		if len(self.timerDigits["milliseconds"]) < 3:
			for i in range(3 - len(self.timerDigits["milliseconds"])):
				self.timerDigits["milliseconds"] = self.timerDigits["milliseconds"] + "0"

		if self.timerDigits["hours"] == "0":
			if self.timerDigits["minutes"] == "0":
				self.label_timer.setText(str(self.timerDigits["seconds"]+"."+self.timerDigits["milliseconds"]))
			else:
				if len(self.timerDigits["seconds"]) == 1:
					self.timerDigits["seconds"] = "0"+self.timerDigits["seconds"]
				self.label_timer.setText(str(self.timerDigits["minutes"]+":"+self.timerDigits["seconds"]+"."+self.timerDigits["milliseconds"]))

		else:
			if len(self.timerDigits["seconds"]) == 1:
				self.timerDigits["seconds"] = "0"+self.timerDigits["seconds"]
			if len(self.timerDigits["minutes"]) == 1:
				self.timerDigits["minutes"] = "0"+self.timerDigits["minutes"]
			self.label_timer.setText(str(self.timerDigits["hours"]+":"+self.timerDigits["minutes"]+":"+self.timerDigits["seconds"]+"."+self.timerDigits["milliseconds"]))


app = QApplication(sys.argv)

window = SpeedcubeTimer()

window.show()

sys.exit(app.exec())