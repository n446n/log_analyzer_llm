console.log("hello");

const dropArea = document.getElementById("drop-log");
console.log(dropArea)

dropArea.addEventListener("dragover", function(event){
    event.preventDefault();
})

dropArea.addEventListener("drop", async function(event){
    event.preventDefault()
    console.log("ログがドロップされました")
    const logFile = event.dataTransfer.files[0];
    console.log(logFile.name)
    const logText = await logFile.text();
    console.log(logText)
    const logResponse = await fetch("/analyze", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({log_text: logText})
    })
    const logResult = await logResponse.json();
    console.log(logResult)
    const logAnswer = document.getElementById("ans");
    const logAnalyze = document.getElementById("alz");
    const logAi = document.getElementById("ai");
    logAnswer.textContent = "ログを受け取りました"
    if (logResult.found){
        logAnswer.textContent = "エラーを" + logResult.error_lines.length + "件検知しました"
        console.log("エラーを" + logResult.error_lines.length + "件検知しました")
        logAnalyze.textContent = logResult.error_lines.join("\n")
        if (logResult.explanation){
            logAi.textContent = logResult.explanation
        }
        else{
            logAi.textContent = logResult.ai_error
        }
    }
    else {
        logAnswer.textContent = "エラーは検出されませんでした"
        logAnalyze.textContent = ""
        logAi.textContent = ""
    }
})