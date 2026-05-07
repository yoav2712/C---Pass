from face_tracker import FaceTracker
tr = FaceTracker(index = 0)
while True:
     frame = tr.get_face_coords()