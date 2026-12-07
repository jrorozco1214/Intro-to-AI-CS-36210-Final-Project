
import './App.css'
import {useDropzone} from "react-dropzone";
import { useCallback, useState } from 'react';
import axios from 'axios';

//here is where our text will be processed from the front end


const DropZone = ({handleSwitch, setReadText, setHighlightedWords, setIsProcessing}) => {

  //when we call on onDrop event that will be passed as a parameter into the useCallback function
  //whenever we call on onDrop event that will be passed as a parameter into the useCallback function
  //the accepted files is our parameter
  //the accepted files is our event object 
  const onDrop = useCallback(async acceptFiles => {

    //condition check if the file is text or pdf

    console.log(acceptFiles);

    const storeFile = acceptFiles[0];

    console.log(storeFile.text());
   
    const fileExtension = storeFile["path"].split('.').pop();

    //Here is check to see if the file extension is txt or pdf
    if(fileExtension !== "txt" && fileExtension !== "pdf"){

      alert("Please use a txt or pdf")
      return;
    }

    console.log(fileExtension);

    const formData = new FormData();

    formData.append('file', storeFile);

    setReadText(await storeFile.text());

    setIsProcessing(true);

    //Here is where the request will be sent to the backend
    try {
      const response = await axios.post('http://127.0.0.1:5000/uploadfile', formData);

      console.log("Made back from teh front")
      console.log(response.data);

      setHighlightedWords(response.data["Found Words"]);

      handleSwitch();

    } catch (error) {
      // console.error('Error uploading file:', error);
      console.log(error)
    } finally {
      setIsProcessing(false);
    }
  },[handleSwitch, setReadText, setHighlightedWords, setIsProcessing])


  const {getRootProps, getInputProps} = useDropzone({onDrop});
 
  return (
    <div {...getRootProps({className: "dropzone"})}>
      <input {...getInputProps()}/>
      <div className="dropzone-content">
        <div className="upload-icon">
          <span>↑</span>
        </div>
        <h1 className="rgb-title">Upload Your Document</h1>
        <p>Drag and drop your Terms and Conditions document here</p>
        <p className="file-types">Supported formats: TXT and PDF</p>
      </div>
    </div>
  );
}

const ProcessingPage = () => {
  return (
    <div className="processing-container">
      <div className="processing-spinner"></div>
      <h1>Analyzing Your Document</h1>
      <p>Please wait while we review your Terms and Conditions.</p>
    </div>
  );
}

//here is where our result page will be of the readings
const ResultPage = ({readText, highlightedWords, handleBackToMain}) => {

  // Get the total risk score
  const riskScore = highlightedWords[0][1];

  // Remove the total risk score from the array
  const wordsToHighlight = highlightedWords.slice(1);

  // Split the text while keeping the matching phrases
  const phrases = wordsToHighlight.map(item => item[0]);

  // Create a regular expression to find all matching phrases
  const regex = new RegExp(
    `(${phrases.map(phrase =>
      phrase.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    ).join('|')})`,
    'gi'
  );

  // Split the original text into matching and non-matching pieces
  const textParts = readText.split(regex);

  return (
    <div className="results-container">

      <div className="results-header">
        <h1>Terms and Conditions Analysis</h1>
        <p>Review your document and identify potentially risky clauses.</p>
      </div>

      <div className="risk-card">
        <h2>Total Risk Score</h2>
        <div className="risk-score">{riskScore}</div>
        <p>Overall document risk assessment</p>
      </div>

      <div className="document-container">
        <h2>Document Analysis</h2>
        <p className="document-description">
          Highlighted phrases indicate potentially risky terms.
          Hover over a phrase to see its risk score.
        </p>

        <div className="document-text">
          {textParts.map((part, index) => {

            // Check whether this piece matches one of our phrases
            const match = wordsToHighlight.find(
              item => item[0].toLowerCase() === part.toLowerCase()
            );

            if (match) {
              return (
                <span
                  key={index}
                  className="highlighted-phrase"
                  title={`Risk Score: ${match[1]}`}
                >
                  {part} ({match[1]})
                </span>
              );
            }

            return <span key={index}>{part}</span>;

          })}
        </div>
      </div>

      <button type = "button" className="back-button" onClick={handleBackToMain}>
        Go back to the main screen
      </button>
    </div>
  );
}

function App() {

  const[showPage, setShowPage] = useState(true);
  const[isProcessing, setIsProcessing] = useState(false);
  const[readText, setReadText] = useState('');
  const[highlightedWords, setHighlightedWords] = useState([]);


  console.log(readText);
  console.log(highlightedWords);

  const handleSwitch = () => {
    setShowPage(false);
  };

  const handleBackToMain = () => {

    setShowPage(true);
  }

  return (
    <div className="app">
      {
        // When you see the tag Drop Zone handleSwitch that is the parameter before the = and the {handleSwitch} is the value or state you want to pass
        isProcessing ? (
          <ProcessingPage />
        ) : showPage ? (
           <DropZone handleSwitch={handleSwitch}
           setReadText = {setReadText}
           setHighlightedWords = {setHighlightedWords}
           setIsProcessing = {setIsProcessing}
           />  
        ) : (
          <ResultPage readText={readText}
          highlightedWords={highlightedWords}
          handleBackToMain={handleBackToMain}
          />
        )
      }
    </div>
  )
}

export default App
