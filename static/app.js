document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("upload-form");
  const fileInput = document.getElementById("audio-file");
  const statusText = document.getElementById("status");
  const transcriptionTextArea = document.getElementById("transcription");
  const downloadButton = document.getElementById("download-button");
  const submitButton = form.querySelector(".primary-button");

  let currentTranscriptionId = null;

  const setStatus = (message, isError = false) => {
    statusText.textContent = message;
    statusText.classList.toggle("error", Boolean(isError));
  };

  const resetTranscription = () => {
    transcriptionTextArea.value = "";
    downloadButton.disabled = true;
    currentTranscriptionId = null;
    statusText.textContent = "";
    statusText.classList.remove("error");
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const [file] = fileInput.files;
    if (!file) {
      setStatus("Selecciona un archivo de audio para comenzar.", true);
      return;
    }

    resetTranscription();
    setStatus("Transcribiendo audio, por favor espera...");
    if (submitButton) {
      submitButton.disabled = true;
    }

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("/api/transcribe", {
        method: "POST",
        body: formData,
      });

      let data;
      try {
        data = await response.json();
      } catch (parseError) {
        throw new Error("No se pudo interpretar la respuesta del servidor.");
      }

      if (!response.ok) {
        const detail = data?.detail || data?.message;
        throw new Error(detail || "No se pudo completar la transcripción.");
      }

      if (!data?.text || !data?.id) {
        throw new Error("La respuesta del servidor no contiene la transcripción.");
      }

      transcriptionTextArea.value = data.text;
      currentTranscriptionId = data.id;
      downloadButton.disabled = false;
      downloadButton.dataset.filename = data.filename || "transcripcion";
      setStatus("Transcripción completada.");
    } catch (error) {
      console.error(error);
      resetTranscription();
      setStatus(error.message || "Ocurrió un error inesperado.", true);
    } finally {
      if (submitButton) {
        submitButton.disabled = false;
      }
    }
  });

  downloadButton.addEventListener("click", (event) => {
    event.preventDefault();
    if (!currentTranscriptionId) {
      return;
    }
    const downloadUrl = `/api/transcriptions/${currentTranscriptionId}/download`;
    window.location.href = downloadUrl;
  });
});
