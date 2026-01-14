import shutil




for a in range(0, 219):
	src = "frame_"+str(a)+"_output.png"
	shutil.copy(src, "another")

