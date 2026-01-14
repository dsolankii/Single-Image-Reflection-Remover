import cv2
import os

# Define the frame dimensions and video output file
frame_width = 270
frame_height = 480
output_video_file = 'output_video.mp4'

# Define the codec and create a VideoWriter object (MP4 codec)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Codec for MP4 file
out = cv2.VideoWriter(output_video_file, fourcc, 20.0, (frame_width, frame_height))


for a in range(0, 218):
    # Read each frame
    frame_path = "./frame_"+str(a)+"_output.png"
    frame = cv2.imread(frame_path)
    
    if frame is None:
        continue
    
    # Resize the frame if necessary (to match the video size)
    frame = cv2.resize(frame, (frame_width, frame_height))
    
    # Write the frame to the video
    out.write(frame)

# Release the VideoWriter object
out.release()

print(f"Video saved as {output_video_file}")
