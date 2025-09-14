
import time
import numpy as np
from pynput import keyboard


timings = []

def capture_password(expected_length=None):
    typed = []
    intervals = []
    last_time = None

    print("Start typing your password:")

    def on_press(key):
        nonlocal last_time
        try:
            if key.char is not None:
                typed.append(key.char)
                current_time = time.time()
                if last_time is not None:
                    intervals.append(current_time - last_time)
                last_time = current_time
        except AttributeError:
            pass

    with keyboard.Listener(on_press=on_press) as listener:
        while True:
            if expected_length and len(typed) >= expected_length:
                listener.stop()
                break

    return typed, intervals


user_password = input("Set your password for enrollment: ")
password_length = len(user_password)


print("\nEnrollment Phase: Type your password 5 times")
for i in range(5):
    typed, attempt = capture_password(expected_length=password_length)
    if ''.join(typed) != user_password:
        print("❌ Typed password does not match! Try again.")
        continue
    timings.append(attempt)
    print(f"✅ Attempt {i+1} captured!\n")


max_len = max(len(t) for t in timings)
normalized = [t + [0]*(max_len - len(t)) for t in timings]
avg_vector = np.mean(normalized, axis=0)

print("Enrollment complete. Average timing vector computed.\n")


print("Login Phase:")
typed, login_attempt = capture_password(expected_length=password_length)
if ''.join(typed) != user_password:
    print("❌ Password text does not match. Access Denied!")
else:
    login_attempt += [0]*(len(avg_vector) - len(login_attempt))
    distance = np.linalg.norm(np.array(login_attempt) - avg_vector)
    threshold = np.mean([np.linalg.norm(np.array(t + [0]*(len(avg_vector)-len(t))) - avg_vector) for t in timings]) * 1.5
    print("Threshold:", threshold)
    print("Euclidean distance:", distance)
    if distance < threshold:
        print("✅ Access Granted!")
    else:
        print("❌ Access Denied!")
