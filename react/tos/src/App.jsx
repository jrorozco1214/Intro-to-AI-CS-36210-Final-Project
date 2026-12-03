import './App.css'
import {useDropzone} from "react-dropzone";
import { useCallback } from 'react';

const DropZone = () => {

  //when we call on onDrop event that will be passed as a parameter into the useCallback function
  //whenever you upload something it will call the function useCallback as the event and pass the file into accept files
  //the accepted files is our parameter
  //the accepted files is our event object 

  const onDrop = useCallback(acceptFiles => {

    console.log(acceptFiles);

    const storeFile = acceptFiles[0];

    console.log(storeFile);



  })

  const {getRootProps, getInputProps} = useDropzone({onDrop});

 
  return (
    <div {...getRootProps()}>
      <input {...getInputProps()} />
      <p>Drag and drop ... TOS that you would like to be read</p>
    </div>
  );
}


function App() {


  return (
    <div>

      <DropZone />
    </div>
  )
}

export default App
