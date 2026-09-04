import cv2
import os
import datetime


class camera():
    def __init__(self):
        pass
        self.fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        self.camera = cv2.VideoCapture(0)

        # Get webcam properties
        self.width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = 30

    def startRecording(self):
        self.writer = cv2.VideoWriter("tempRecording.mp4", self.fourcc, self.fps, (self.width, self.height))
        while True:
            self.success, self.frame = self.camera.read()

            if not self.success:
                print("Failed to read from webcam")
                break

            # Save frame to video
            self.writer.write(self.frame)

            # Display webcam
            cv2.imshow("Webcam", self.frame)

            if cv2.waitKey(1) == ord("q"):
                self.stopRecording()
                break


    def stopRecording(self):
        videoTitle = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.camera.release()
        self.writer.release()
        cv2.destroyAllWindows()
        
        self.videoPath = f"{videoTitle}.mp4"
        os.rename("tempRecording.mp4", self.videoPath)
        print(f"Recording saved as {self.videoPath}")


    def uploadVideo(self):
        pass

        return(self.videoID)








if __name__ == "__main__":
    newCamera = camera()
    newCamera.startRecording()