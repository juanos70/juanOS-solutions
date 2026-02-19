import wave
import math
import struct

def generate_tone(frequency, duration, volume=0.5, sample_rate=44100):
    n_samples = int(sample_rate * duration)
    data = []
    for i in range(n_samples):
        value = int(volume * 32767.0 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
        data.append(value)
    return data

def save_wav(filename, data, sample_rate=44100):
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 2 bytes (16-bit)
        wav_file.setframerate(sample_rate)
        
        # Convert audio data to packed binary data
        packed_data = struct.pack('<' + ('h' * len(data)), *data)
        wav_file.writeframes(packed_data)

# Ding Dong parameters
# Ding: Higher pitch (e.g., 600-800Hz), fades out
# Dong: Lower pitch (e.g., 500-600Hz), fades out longer

sample_rate = 44100

# "Ding" - E5 (~659 Hz)
ding_duration = 1.0
ding_freq = 659.25
ding_data = generate_tone(ding_freq, ding_duration, volume=0.8)

# Apply fade out to Ding
for i in range(len(ding_data)):
    ding_data[i] = int(ding_data[i] * (1 - i/len(ding_data))**2)

# "Dong" - C5 (~523 Hz)
dong_duration = 1.5
dong_freq = 523.25
dong_data = generate_tone(dong_freq, dong_duration, volume=0.8)

# Apply fade out to Dong
for i in range(len(dong_data)):
    dong_data[i] = int(dong_data[i] * (1 - i/len(dong_data))**2)

# Combine with a small gap
gap_duration = 0.1
gap_data = [0] * int(sample_rate * gap_duration)

full_sound = ding_data + gap_data + dong_data

save_wav('ding_dong.wav', full_sound)
print("ding_dong.wav created successfully")
