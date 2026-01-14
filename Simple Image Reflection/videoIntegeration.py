import cv2 
import os 
import subprocess

class videoIntegeration:
    def __init__(self, filePath):
        self.folderName = filePath


    def run_command(self, command):
        try:
            # Start the process
            process = subprocess.Popen(
                command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )

            # Stream real-time output
            print("Command output:\n")
            while True:
                # Read a line from stdout
                output = process.stdout.readline()
                if output == "" and process.poll() is not None:
                    break
                if output:
                    print(output.strip())  # Print each line immediately

            # Check if there are any errors
            if process.returncode != 0:
                print("\nError output:")
                for line in process.stderr:
                    print(line.strip())

        except Exception as e:
            print(f"Exception occurred: {e}")

    def createFolder(self):
        

        if not os.path.exists("./images/"+self.folderName):
            os.mkdir("./images/"+self.folderName)

            os.mkdir("./images/"+self.folderName+"/input")
            os.mkdir("./images/"+self.folderName+"/output")
        else:
            print(f"Folder  already exists.")

    def save_frames(self):
        cap = cv2.VideoCapture(self.folderName)

        if not cap.isOpened():
            print('video nahi khuli')

        self.frame_count = 0
        self.path = "./images/"+self.folderName

        if (cap.isOpened()):
            self.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        while (cap.isOpened()):
            ret, frame = cap.read()
            if not ret:
                print("End of video or cannot read frame.")
                break  # Exit loop if no frame is read

            if cv2.waitKey(25) & 0xFF == ord('q'):
                break

            frame_file_name = self.path+"/input/frame_"+str(self.frame_count)+".png"
            cv2.imwrite(frame_file_name, frame)

            self.frame_count+=1

            cv2.imshow("Video", frame)
        cap.release()
        cv2.destroyAllWindows()
    def img_to_np(self, input, H, W):
        from bin.dataset import loadTestds, loadDs, mean, std, padsize

        image = input[:, :, padsize:H - padsize, padsize:W - padsize].clone()
        input_numpy = image[:, :, :H, :W].clone().cpu().numpy().reshape(3, H - padsize * 2, W - padsize * 2).transpose(1, 2, 0)
        for i in range(3):
            input_numpy[:, :, i] = input_numpy[:, :, i] * std[i] + mean[i]
        return input_numpy
    def feed_model(self):
        import os
        import argparse
        import numpy as np
        from skimage.metrics import structural_similarity as ssim, peak_signal_noise_ratio as psnr
        from PIL import Image
        from tqdm import tqdm
        import torch
        from torch.utils.data import DataLoader
        from bin.imageScales import imageScale, imageGridCreator
        from model import model_
        from datetime import datetime
        from bin.dataset import loadTestds, loadDs, mean, std, padsize

        # Initialize generator model
        Generator = model_().to("cpu")
        Generator.eval()
        Generator.load_state_dict(torch.load("trained_model_v4.pth", map_location="cpu"))

        output_path = f"images/{self.folderName}/output"
        # Load dataset
        test_dataset = loadDs(f"images/{self.folderName}")

        # Initialize variables for PSNR/SSIM calculations
        all_psnr = 0.0
        all_ssim = 0.0
        html_report = "<html><head><style>body{font-family:Arial,sans-serif;background-color:#f4f4f9;color:#333;margin:0;padding:0;}h1{text-align:center;color:#4CAF50;margin-top:20px;}table{width:80%;margin:20px auto;border-collapse:collapse;background-color:#fff;box-shadow:0 2px 10px rgba(0,0,0,0.1);}th,td{padding:15px;text-align:center;border:1px solid #ddd;}th{background-color:#4CAF50;color:white;font-size:18px;}tr:nth-child(even){background-color:#f9f9f9;}tr:hover{background-color:#f1f1f1;}.image-cell img{max-width:100px;height:auto;border-radius:5px;}</style></head><body><h1>Image Processing Results</h1><table><tr><th>Image Name</th><th>Input</th><th>Output</th></tr>"

        # Process images
        for image_num in tqdm(range(len(test_dataset))):
            data = test_dataset[image_num]
            R = data["R"].to("cpu")

            # Pad and reshape image
            _, first_h, first_w = R.size()
            R = torch.nn.functional.pad(R, (0, (R.size(2) // 16) * 16 + 16 - R.size(2), 0, (R.size(1) // 16) * 16 + 16 - R.size(1)), "constant")
            R = R.view(1, 3, R.size(1), R.size(2))

            # Generate output using the model
            with torch.no_grad():
                output = Generator(R)

            output_np = np.clip(self.img_to_np(output, first_h, first_w) + 0.015, 0, 1)
            R_np = self.img_to_np(R, first_h, first_w)
            final_output = np.fmin(output_np, R_np)

            # Save output image
            output_image_filename = f"{data['Name']}_output.png"
            output_image_path = os.path.join(output_path, output_image_filename)
            Image.fromarray(np.uint8(final_output * 255)).save(output_image_path)

            # Save input image for HTML display
            input_image_filename = f"{data['Name']}_input.png"
            input_image_path = os.path.join(output_path, input_image_filename)
            Image.fromarray(np.uint8(R_np * 255)).save(input_image_path)


    def convert_to_video(self):
        output_video_file = "./images/"+self.folderName+"/output/output.mp4"

        # Define the codec and create a VideoWriter object (MP4 codec)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Codec for MP4 file
        out = cv2.VideoWriter(output_video_file, fourcc, 20.0, (self.width, self.height))


        for a in range(0, self.frame_count+1):
            # Read each frame
            frame_path = "./images/"+self.folderName+"/frame_"+str(a)+"_output.png"
            frame = cv2.imread(frame_path)
            
            if frame is None:
                continue
            
            # Resize the frame if necessary (to match the video size)
            frame = cv2.resize(frame, (self.width, self.height))
            
            # Write the frame to the video
            out.write(frame)

        # Release the VideoWriter object
        out.release()

        print(f"Video saved as {output_video_file}")


