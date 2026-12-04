import './App.css'
import {useDropzone} from "react-dropzone";
import { useCallback, useState } from 'react';

//here is where our text will be processed from the front end
const DropZone = ({handleSwitch}) => {

  //when we call on onDrop event that will be passed as a parameter into the useCallback function
  //whenever you upload something it will call the function useCallback as the event and pass the file into accept files
  //the accepted files is our parameter
  //the accepted files is our event object 
  const onDrop = useCallback(async acceptFiles => {

    //condition check if the file is text or pdf

    console.log(acceptFiles);

    const storeFile = acceptFiles[0];
    
    const fileExtension = storeFile["path"].split('.').pop();

    //Here is check to see if the file extension is txt or pdf
    if(fileExtension !== "txt" && fileExtension !== "pdf"){

      alert("Please use a txt or pdf")
      return;
    }

    console.log(fileExtension);

    const formData = new FormData();

    formData.append('file', storeFile);

    //Here is where the request will be sent to the backend
    try {
      const response = await fetch('http://127.0.0.1:5000/uploadfile', {
        method: 'POST',
        body: formData,
      });

      if(response.ok){

        handleSwitch();
      }

    } catch (error) {
      console.error('Error uploading file:', error);
    }
  },[handleSwitch])

  const {getRootProps, getInputProps} = useDropzone({onDrop});
 
  return (
    <div {...getRootProps()} >
      <input {...getInputProps()}/>
      <p>Drag and drop ... TOS that you would like to be read</p>
    </div>
  );
}

//here is where our result page will be of the readings
const ResultPage = () => {

  return(
    <div>
      <p>
        {"Hi"}
      </p>
    </div>
  )
}

function App() {

  const[showPage, setShowPage] = useState(true);

  const handleSwitch = () => {
    setShowPage(false);
  };

  return (
    <div>
      {
        showPage ? (
           <DropZone handleSwitch={handleSwitch}/>   
        ) : (
          <ResultPage/>
        )
      }
    </div>
  )
}

export default App
