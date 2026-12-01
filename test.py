import util.clean as clean
import util.read as read
import util.risk as risk

from tkinter import *
import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES
import customtkinter as ctk
from pathvalidate import is_valid_filepath
import os


print("Executing")

def testRun(filePath):
    text = read.read_txt(filePath)
    text = clean.remove_filler_words(text.lower())
    cleaned_text = clean.turnToRoot(text)

    score, matches = risk.score_text(cleaned_text)

    print("Risk Score:", score)

    for phrase, weight in matches:
        print(f"Found: {phrase}")

def checkFilePath(filePath):

    print(type(filePath))

    cleanedFilePath = filePath.strip('"').strip("'")

    if os.path.isfile(cleanedFilePath):
        print("File is valid")

        testRun(cleanedFilePath)
    else:
        print("File does not exist, please try again")

def test(event):

    print(event.data)
    print("Made it to test")


def createGui():

    # print("Made it to the create gui")

    # #the border
    # root = Tk()
    # root.title("TOS Detector")
    # root.geometry("500x500")

    # # #inside the frame

    # # # #whenever you create buttons and entries you have to use the frame to add to it
    # filePathLabel  = tk.Label(root, text = "TOS File Path:")
    
    # filePath= StringVar()
    # filePathEntry = tk.Entry(root, textvariable=filePath, width=30)

    # submitButton = tk.Button(root, text = "Submit", width=7, height=2, command = lambda: checkFilePath(filePath.get()))

    # entryWidget = Entry(root)

    # #setting up the rows and columns
    # root.columnconfigure(0, weight = 1)
    # root.columnconfigure(1, weight = 1)
    # root.columnconfigure(2, weight = 1)
    # root.columnconfigure(3, weight = 1)
    # root.columnconfigure(4, weight = 1)
    # root.rowconfigure(0, weight = 1)
    # root.rowconfigure(1, weight = 1)
    # root.rowconfigure(2, weight = 1)
    # root.rowconfigure(3, weight = 1)
    # root.rowconfigure(4, weight = 1)

    # #placing the labels and buttons in the grid
    # filePathLabel.grid(row = 2, column = 2, sticky="e")
    # filePathEntry.grid(row = 2, column = 3, sticky="w")
    # submitButton.grid(row = 3, column=3, sticky= 'nw')
    # entryWidget.grid(row = 1, column=2)

    # #this is what runs the program
    # root.mainloop()

    root = ctk.CTk()
    root.title("TOS Detector")
    root.geometry("300x200")

    TkinterDnD.require(root)

    # # #inside the frame

    # # # #whenever you create buttons and entries you have to use the frame to add to it
    filePathLabel  = ctk.CTkLabel(root, text = "TOS File Path:")
    
    filePath= StringVar()
    filePathEntry = ctk.CTkEntry(root, textvariable=filePath, width=200)

    submitButton = ctk.CTkButton(root, text = "Submit", width=7, height=2, command = lambda: checkFilePath(filePath.get()))

    entry = ctk.CTkEntry(root, width=200, placeholder_text="Drag pdf or text file...")
    entry.drop_target_register(DND_FILES)
    entry.dnd_bind("<<Drop>>", test)

    # #setting up the rows and columns
    root.columnconfigure(0, weight = 1)
    root.columnconfigure(1, weight = 1)
    root.columnconfigure(2, weight = 1)
    root.columnconfigure(3, weight = 1)
    root.columnconfigure(4, weight = 1)
    root.rowconfigure(0, weight = 1)
    root.rowconfigure(1, weight = 1)
    root.rowconfigure(2, weight = 1)
    root.rowconfigure(3, weight = 1)
    root.rowconfigure(4, weight = 1)

    # #placing the labels and buttons in the grid
    filePathLabel.grid(row = 1, column = 0)
    filePathEntry.grid(row = 1, column = 1)
    submitButton.grid(row = 2, column=1)

    entry.grid(row = 0, column = 1)

    # #this is what runs the program
    root.mainloop()
    

if __name__ == "__main__":

    print("about to enter teh function")
    createGui()