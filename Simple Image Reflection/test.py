import videoIntegeration

video = videoIntegeration.videoIntegeration("./output_video.mp4")
video.createFolder()
video.save_frames()
video.feed_model()
video.convert_to_video()
