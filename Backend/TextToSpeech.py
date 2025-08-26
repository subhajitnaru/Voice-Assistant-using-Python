import  pygame #NOTE: Import pygame library for handling audio playlock
import random #NOTE: Import random for generating random choices
import asyncio #NOTE: Import for asynchronous operations
import edge_tts #NOTE: Import edge_tts for text-to-speech funtionality
import os #NOTE: Import os for file path handling
from dotenv import dotenv_values #NOTE: Import dotenv for reading environment variables from a .env file

#NOTE: Load environment variables from a .env file
env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice") #NOTE: Get the AssistantVoice from the environment variables

#NOTE: Asynchronous function to convert text to an audio file
async def TextToAudioFile(text) -> None:
    file_path = r"Data\speech.mp3"

    # Ensure Data directory exists
    os.makedirs("Data", exist_ok=True)

    # Remove old file if it exists
    if os.path.exists(file_path):
        os.remove(file_path)

    # Create new speech
    try:
        communicate = edge_tts.Communicate(text, AssistantVoice, pitch='+5Hz', rate='+13%')
        await communicate.save(file_path)
        print("Speech saved successfully.")
    except Exception as e:
        print(f"Error generating speech: {e}")

#NOTE: Function to manage Text To speech functionality
def TTS(Text, func=lambda r=None: True):
  while True:
    try:
      #NOTE: Convert text to an audio file asynchronously
      asyncio.run(TextToAudioFile(Text))

      #NOTE:Initialize pygame mixer for audio playback
      pygame.mixer.init()
      #NOTE: Load the generated speech file into pygame mixer
      pygame.mixer.music.load(r"Data\speech.mp3")
      pygame.mixer.music.play() #NOTE: Play the audio

      #Loop until the audio is done playing or the function stops
      while pygame.mixer.music.get_busy():
        if func() == False: #NOTE: Check if the external function returns False
          break
        pygame.time.Clock().tick(10) #NOTE: Limit the loop time  to 10 ticks per second
      return True #NOTE: Return True if the audio played successfully
    except Exception as e: #NOTE: Handle any exception during the process
      print(f"Error in TTS: {e}")
    finally:
      try:
        #NOTE: Call the Provided function with false to signal the end of TTS
        func(False)
        pygame.mixer.music.stop() #NOTE: Stop the audio playback
        pygame.mixer.quit() #NOTE: Quit the pygame mixer
      except Exception as e: #NOTE: Handle any exceptions during cleanup
        print(f"Error in finnally block: {e}")

#NOTE: Function to manage Text To speech with additional responses for long text
def TextToSpeech(Text, func=lambda r=None: True):
  Data = str(Text).split(".") #NOTE: Split  the text by periods into a list of sentances

  #NOTE: List of Predefined responses for causes where the text is too long
  responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

  #NOTE:If the text is very long (more than 4 sentances and 250 characters),  add a response  message
  if len(Data) > 4 and len(Text) >= 250:
    TTS(" ".join(Text.split(".")[0:2]) + ". " + random.choice(responses), func)

    #NOTE: Otherwise, just play the whole text
  else:
    TTS(Text, func)


#NOTE: Main Execution loop
if __name__ == "__main__":
  while True:
    #NOTE: Prompt user for input and pass it  to Text to speech function
    TextToSpeech(input("Enter the text: "))

