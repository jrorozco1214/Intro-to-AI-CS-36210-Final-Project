
import './App.css'
import {useDropzone} from "react-dropzone";
import { useCallback, useState } from 'react';
import axios from 'axios';

//here is where our text will be processed from the front end


const DropZone = ({handleSwitch, setReadText, setHighlightedWords, setIsProcessing, setFileHeaders, setGroupedClauses}) => {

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
      const response = await axios.post(`${import.meta.env.VITE_API_URL}/uploadfile`, formData);

      console.log("Made back from teh front");
      console.log(response);

      setHighlightedWords(response.data["Found Words"]);
      setFileHeaders(response.data["Headers of Results"]);
      setGroupedClauses(response.data["Grouped Clauses"]);

      handleSwitch();

    } catch (error) {
      // console.error('Error uploading file:', error);
      console.log(error)
    } finally {
      setIsProcessing(false);
    }
  },[handleSwitch, setReadText, setHighlightedWords, setIsProcessing, setFileHeaders, setGroupedClauses])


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
//Ai was used for this part of the project to figure out how to highlight text and display a tooltip with it


const ResultPage = ({ readText, highlightedWords, handleBackToMain, fileHeaders, groupedClauses }) => {

    // Convert backend headers into readable text
    const headerText = Array.isArray(fileHeaders)
        ? fileHeaders.join("\n")
        : String(fileHeaders ?? "");

    // Extract document analysis information
    const label =
        headerText.match(/Label:\s*(.+)/i)?.[1]?.trim() ?? "Unknown";

    const riskProbability =
        headerText.match(/Risk Probability:.*?\(([\d.]+%?)\)/i)?.[1] ?? "N/A";

    const paragraphsAnalyzed =
        headerText.match(/Paragraphs Analyzed:\s*(\d+)/i)?.[1] ?? "N/A";

    const maxParagraphRisk =
        headerText.match(/Max Paragraph Risk:\s*([\d.]+%?)/i)?.[1] ?? "N/A";


    // Extract phrase, weight, and contribution from backend strings
    const wordsToHighlight = (Array.isArray(highlightedWords) ? highlightedWords : [])
        .map(item => {

            if (typeof item === "string") {

                const match = item.match(
                    /^\s*\d+\s+(.+?)\s+([+-]?\d+\.\d+)\s+([\d.]+%)\s*$/
                );

                if (!match) {
                    console.log("Could not parse phrase:", item);
                    return null;
                }

                return {
                    phrase: match[1].trim(),
                    weight: match[2],
                    contribution: match[3]
                };
            }

            return null;
        })
        .filter(item => item !== null);


    // Sort phrases by length so longer phrases are matched first
    const phrases = wordsToHighlight
        .map(item => item.phrase)
        .sort((a, b) => b.length - a.length);


    // Escape special regex characters in phrases
    const escapedPhrases = phrases.map(phrase =>
        phrase.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    );


    // Create regex to locate phrases throughout the document
    const regex = escapedPhrases.length > 0
        ? new RegExp(`(${escapedPhrases.join("|")})`, "gi")
        : null;


    // Split document while preserving matching phrases
    const textParts = regex && readText
        ? readText.split(regex)
        : [readText ?? ""];


    // Generate summary based on analysis results
    const summary = label.toLowerCase() === "malicious"
        ? `This document was classified as potentially malicious, with a risk probability of ${riskProbability}. The analysis identified potentially concerning terms and clauses that may affect your rights, account access, or financial obligations. Review the highlighted phrases and grouped clause findings carefully.`
        : `This document was classified as non-malicious, with a risk probability of ${riskProbability}. However, the analysis identified some potentially concerning terms and clauses. Review the highlighted phrases and grouped clause findings to better understand the agreement before accepting it.`;


    console.log("Parsed highlighted phrases:", wordsToHighlight);


    return (
        <div className="results-container">

            <div className="results-header">

                <button
                    type="button"
                    className="back-button"
                    onClick={handleBackToMain}
                >
                    Go back to the main screen
                </button>

                <h1>Terms and Conditions Analysis</h1>
                <p>Review your document and identify potentially risky clauses.</p>

            </div>


            <div className="document-container">

                <h2>Document Analysis</h2>


                {/* Analysis Statistics */}

                <div className="file-header-details">

                    <div className="header-detail">
                        <h3>Classification</h3>

                        <div className={`risk-score ${label.toLowerCase()}`}>
                            {label}
                        </div>
                    </div>


                    <div className="header-detail">
                        <h3>Risk Probability</h3>

                        <div className="risk-score">
                            {riskProbability}
                        </div>
                    </div>


                    <div className="header-detail">
                        <h3>Paragraphs Analyzed</h3>

                        <div className="risk-score">
                            {paragraphsAnalyzed}
                        </div>
                    </div>


                    <div className="header-detail">
                        <h3>Max Paragraph Risk</h3>

                        <div className="risk-score">
                            {maxParagraphRisk}
                        </div>
                    </div>

                </div>


                {/* Grouped Clause Findings */}

                <div className="grouped-clauses-section">

                    <h2>Grouped Clause Findings</h2>

                    {Array.isArray(groupedClauses) && groupedClauses.length > 0 ? (

                        <div className="grouped-clauses-list">

                            {groupedClauses
                                .filter(item =>
                                    item.trim() !== "" &&
                                    !item.includes("Grouped Malicious Clause Findings:") &&
                                    !item.includes("----------------------------------------------------")
                                )
                                .map((item, index) => {

                                    // Identify clause headings
                                    if (item.trim().startsWith("[")) {

                                        return (
                                            <h3 key={index} className="grouped-clause-heading">
                                                {item.trim()}
                                            </h3>
                                        );
                                    }

                                    // Display matched phrases and explanations
                                    return (
                                        <p key={index} className="grouped-clause-description">
                                            {item.replace(/^\s*->\s*/, "").trim()}
                                        </p>
                                    );

                                })}

                        </div>

                    ) : (

                        <p>No grouped clause findings were identified.</p>

                    )}

                </div>

                <p className="document-description">
                    Highlighted phrases indicate potentially risky terms.
                    Hover over a highlighted phrase to see its weight and contribution.
                </p>


                {/* Original Uploaded Document */}

                <div className="document-text">

                    {textParts.map((part, index) => {

                        const match = wordsToHighlight.find(
                            item => item.phrase.toLowerCase() === part.toLowerCase()
                        );


                        if (match) {

                            return (
                                <span
                                    key={index}
                                    className="highlighted-phrase"
                                >
                                    {part}

                                    <span className="phrase-tooltip">
                                        Weight: {match.weight}
                                        <br />
                                        Contribution: {match.contribution}
                                    </span>

                                </span>
                            );

                        }


                        return (
                            <span key={index}>
                                {part}
                            </span>
                        );

                    })}

                </div>

            </div>

        </div>
    );
};


function App() {

  const[showPage, setShowPage] = useState(true);
  const[isProcessing, setIsProcessing] = useState(false);
  const[readText, setReadText] = useState('');
  const[highlightedWords, setHighlightedWords] = useState([]);
  const[fileHeaders, setFileHeaders] = useState([]);
  const[groupedClauses, setGroupedClauses] = useState([]);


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
           setFileHeaders = {setFileHeaders}
           setGroupedClauses={setGroupedClauses}
           />  
        ) : (
          <ResultPage readText={readText}
          highlightedWords={highlightedWords}
          fileHeaders={fileHeaders}
          groupedClauses={groupedClauses}
          handleBackToMain={handleBackToMain}
          />
        )
      }
    </div>
  )
}

export default App
