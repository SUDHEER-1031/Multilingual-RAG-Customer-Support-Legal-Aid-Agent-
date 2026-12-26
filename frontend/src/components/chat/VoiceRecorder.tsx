"use client";

import React, { useRef, useState } from "react";
import { Loader2, Mic, Square } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { SupportedLanguage } from "@/lib/types";

interface VoiceRecorderProps {
  languageHint: SupportedLanguage | "auto";
  onTranscript: (text: string, detectedLanguage: string) => void;
  onError: (message: string) => void;
  labels: {
    record: string;
    stop: string;
    listening: string;
    transcribing: string;
  };
}

export function VoiceRecorder({
  languageHint,
  onTranscript,
  onError,
  labels,
}: VoiceRecorderProps) {
  const [recording, setRecording] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);

  const startRecording = async () => {
    onError("");
    if (typeof navigator === "undefined" || !navigator.mediaDevices?.getUserMedia) {
      onError("Microphone recording is not supported in this browser.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mimeType = MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
      const recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);

      chunksRef.current = [];
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        const blob = new Blob(chunksRef.current, { type: mimeType || "audio/webm" });
        if (blob.size === 0) {
          onError("No audio captured. Please speak clearly and try again.");
          return;
        }
        setTranscribing(true);
        try {
          const form = new FormData();
          form.append("audio", blob, "voice-query.webm");
          form.append("language", languageHint);
          const result = await apiFetch<{
            text: string;
            detected_language: string;
            model: string;
          }>("/voice/transcribe", { method: "POST", body: form });

          if (!result.text) {
            onError("No speech could be recognized. Please try recording again.");
          } else {
            onTranscript(result.text, result.detected_language);
          }
        } catch (err) {
          const msg = err instanceof Error ? err.message : "Voice transcription failed.";
          onError(msg);
        } finally {
          setTranscribing(false);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch (err) {
      const msg =
        err instanceof DOMException && err.name === "NotAllowedError"
          ? "Microphone access was denied. Allow microphone permissions in your browser settings."
          : "Could not access microphone device.";
      onError(msg);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    setRecording(false);
  };

  if (transcribing) {
    return (
      <button
        type="button"
        disabled
        title={labels.transcribing}
        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-xs font-medium"
      >
        <Loader2 className="h-4 w-4 animate-spin" />
        <span className="hidden sm:inline">{labels.transcribing}</span>
      </button>
    );
  }

  return (
    <button
      type="button"
      onClick={recording ? stopRecording : startRecording}
      title={recording ? labels.stop : labels.record}
      className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border text-xs font-medium transition-colors ${
        recording
          ? "border-rose-500 bg-rose-600 text-white animate-pulse"
          : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-700"
      }`}
    >
      {recording ? <Square className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
      <span className="hidden sm:inline">{recording ? labels.stop : labels.record}</span>
    </button>
  );
}
