import cv2 
import os 


def delete_files_in_directory(directory_path):
   try:
     files = os.listdir(directory_path)
     for file in files:
       file_path = os.path.join(directory_path, file)
       if os.path.isfile(file_path):
         os.remove(file_path)
     print("All files deleted successfully.")
   except OSError:
     print("Error occurred while deleting files.")

try:
    os.mkdir("frames")
    os.mkdir("frames_changed")
except:
    print("dirs already exist")

delete_files_in_directory("frames")
delete_files_in_directory("frames_changed")


videoSrc = "./input2.mp4"


cap = cv2.VideoCapture(videoSrc)

if not cap.isOpened():
    print('nahi khula')

frame_count = 0

while (cap.isOpened()):
    ret, frame = cap.read()

    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

    frame_file_name = "./frames/frame_"+str(frame_count)+".png"
    cv2.imwrite(frame_file_name, frame)
    frame_count+=1

    cv2.imshow("Video", frame)

cv2.release()
cv2.destroyAllWindows()


