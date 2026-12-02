<template>
  <div
    class="min-h-screen bg-gradient-to-br from-emerald-900 via-slate-900 to-black relative overflow-hidden"
  >
    <!-- Animated Background Elements -->
    <div class="absolute inset-0 overflow-hidden">
      <div
        class="absolute -top-40 -right-40 w-80 h-80 bg-emerald-400 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse"
      ></div>
      <div
        class="absolute -bottom-40 -left-40 w-80 h-80 bg-white rounded-full mix-blend-multiply filter blur-xl opacity-10 animate-pulse delay-1000"
      ></div>
      <div
        class="absolute top-40 left-1/2 w-60 h-60 bg-emerald-300 rounded-full mix-blend-multiply filter blur-xl opacity-15 animate-bounce delay-500"
      ></div>
    </div>

    <div class="relative z-10 mt-16 container mx-auto px-4 py-8">
      <!-- Header -->
      <header class="text-center mb-12 animate-fade-in">
        <h1
          class="text-4xl md:text-6xl font-bold mb-4 bg-gradient-to-r from-green-950 via-emerald-100 to-white text-transparent bg-clip-text"
        >
          AI Proofreading | Jacksonciek
        </h1>
        <p class="text-lg text-gray-300 max-w-2xl mx-auto">
          Transform your writing with advanced AI-powered proofreading
          technology
        </p>
        <p class="mt-4 text-xs text-gray-400">
          Original version: Flask + LangChain + OpenAI GPT-4.1 + Cloudinary.
          This demo uses prepared results, with no backend.
        </p>
      </header>

      <!-- Main Card -->
      <div class="max-w-4xl mx-auto">
        <!-- Input Section -->
        <div class="glass-card mb-8 p-6 md:p-8 rounded-2xl animate-slide-up">
          <div class="flex flex-col md:flex-row gap-4 mb-6">
            <!-- Mode Selection -->
            <div data-tour="modes" class="flex bg-black/20 rounded-xl p-1 flex-shrink-0">
              <button
                v-for="mode in modes"
                :key="mode.id"
                @click="activeMode = mode.id"
                :class="[
                  'px-4 py-2 rounded-lg transition-all cursor-pointer duration-300 text-sm font-medium',
                  activeMode === mode.id
                    ? 'bg-emerald-500 text-white shadow-lg transform scale-105'
                    : 'text-gray-300 hover:text-white hover:bg-white/10',
                ]"
              >
                {{ mode.label }}
              </button>
            </div>

            <!-- Language Selection -->
            <select
              data-tour="language"
              v-model="selectedLanguage"
              class="glass-input cursor-pointer text-black flex-shrink-0 min-w-[140px]"
            >
              <option value="indonesian" class="text-black">Indonesian</option>
              <option value="english" class="text-black">English</option>
            </select>

            <button
              data-tour="reset"
              @click="resetDemo"
              class="btn-secondary flex-shrink-0 md:ml-auto"
              :disabled="isLoading"
            >
              Reset demo
            </button>
          </div>

          <!-- Demo scenario chips -->
          <div data-tour="chips" class="flex flex-wrap gap-2 mb-4">
            <button
              v-for="s in scenarios"
              :key="s.id"
              @click="selectScenario(s)"
              :disabled="isLoading"
              :class="[
                'px-3 py-1.5 rounded-full text-sm border transition-all cursor-pointer',
                selectedScenario && selectedScenario.id === s.id
                  ? 'bg-emerald-500 border-emerald-400 text-white'
                  : 'border-white/20 text-gray-300 hover:border-emerald-400 hover:text-white',
              ]"
            >
              {{ s.label }}
            </button>
          </div>

          <!-- Text Input Mode -->
          <div v-if="activeMode === 'text'" class="space-y-4">
            <textarea
              :value="textInput"
              placeholder="Demo mode: pick one of the sample texts above"
              class="glass-input w-full h-40 resize-none"
              readonly
            ></textarea>

            <button
              data-tour="run"
              @click="proofreadText"
              :disabled="!textInput.trim() || isLoading"
              class="btn-primary cursor-pointer  w-full md:w-auto"
            >
              <span v-if="isLoading" class="flex items-center gap-2">
                <div
                  class="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"
                ></div>
                Processing...
              </span>
              <span v-else>Proofread Text</span>
            </button>
          </div>

          <!-- Document Upload Mode -->
          <div v-else class="space-y-4">
            <div
              class="border-2 border-dashed rounded-xl p-6 text-center border-gray-600 text-gray-400"
            >
              <p class="text-sm">
                Demo mode: uploads are disabled. Pick one of the sample
                documents above.
              </p>
            </div>

            <div v-if="selectedFile" data-tour="preview" class="glass-card p-4 rounded-lg space-y-4">
              <div class="flex items-center gap-3">
                <svg
                  class="w-8 h-8 text-emerald-400"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
                <div class="flex-1">
                  <p class="text-white font-medium">{{ selectedFile.name }}</p>
                  <p class="text-gray-400 text-sm">Sample document</p>
                </div>
              </div>
              <iframe
                :src="selectedFile.url"
                :title="selectedFile.name"
                class="w-full h-72 rounded-lg bg-white"
              ></iframe>
            </div>

            <button
              data-tour="run-doc"
              @click="proofreadDocument"
              :disabled="!selectedFile || isLoading"
              class="btn-primary cursor-pointer w-full md:w-auto"
            >
              <span v-if="isLoading" class="flex items-center gap-2">
                <div
                  class="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"
                ></div>
                Processing Document...
              </span>
              <span v-else>Proofread Document</span>
            </button>
          </div>
        </div>

        <!-- Results Section -->
        <div v-if="results.length > 0" class="space-y-6">
          <div
            v-for="(result, index) in results"
            :key="index"
            class="glass-card p-6 md:p-8 rounded-2xl animate-slide-up"
            :style="{ animationDelay: `${index * 0.1}s` }"
          >
            <div class="mb-6">
              <h3
                class="text-xl font-semibold text-white mb-4 flex items-center gap-2"
              >
                <svg
                  class="w-6 h-6 text-emerald-400"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                Proofreading Result
                {{ results.length > 1 ? `#${index + 1}` : "" }}
              </h3>
            </div>

            <!-- Original vs Corrected Text -->
            <div :data-tour="index === 0 ? 'results' : null" class="grid md:grid-cols-2 gap-6 mb-6">
              <!-- Original Text -->
              <div class="space-y-3">
                <h4
                  class="text-lg font-medium text-gray-300 flex items-center gap-2"
                >
                  <span class="w-3 h-3 bg-red-400 rounded-full"></span>
                  Original Text
                </h4>
                <div class="glass-card p-4 rounded-lg max-h-60 overflow-y-auto">
                  <p class="text-gray-300 leading-relaxed whitespace-pre-wrap">
                    {{ result.original_text }}
                  </p>
                </div>
              </div>

              <!-- Corrected Text -->
              <div class="space-y-3">
                <h4
                  class="text-lg font-medium text-gray-300 flex items-center gap-2"
                >
                  <span class="w-3 h-3 bg-emerald-400 rounded-full"></span>
                  Corrected Text
                </h4>
                <div class="glass-card p-4 rounded-lg max-h-60 overflow-y-auto">
                  <p class="text-white leading-relaxed whitespace-pre-wrap">
                    {{ result.edited_text }}
                  </p>
                </div>
              </div>
            </div>

            <!-- Summary -->
            <div v-if="result.condensed_summary" class="mb-6">
              <h4 class="text-lg font-medium text-gray-300 mb-3">Summary</h4>
              <div class="glass-card p-4 rounded-lg">
                <p class="text-gray-300 italic">
                  {{ result.condensed_summary }}
                </p>
              </div>
            </div>

            <!-- Actions -->
            <div :data-tour="index === 0 ? 'actions' : null" class="flex flex-wrap gap-3">
              <button @click="toggleDetails(index)" class="btn-secondary">
                <span class="flex items-center gap-2">
                  <svg
                    :class="[
                      'w-4 h-4 transition-transform',
                      showDetails[index] ? 'rotate-180' : '',
                    ]"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M19 9l-7 7-7-7"
                    />
                  </svg>
                  {{ showDetails[index] ? "Hide" : "Show" }} Details
                </span>
              </button>

              <button
                @click="copyToClipboard(result.edited_text)"
                class="btn-secondary"
              >
                <span class="flex items-center gap-2">
                  <svg
                    class="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                    />
                  </svg>
                  Copy Result
                </span>
              </button>

              <button @click="downloadReport" class="btn-secondary">
                <span class="flex items-center gap-2">
                  <svg
                    class="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                  </svg>
                  Download Report (CSV)
                </span>
              </button>

              <a
                v-if="resultSource && resultSource.pdf"
                :href="`${resultSource.pdf}#page=${result.page || resultSource.page}`"
                target="_blank"
                class="btn-secondary"
              >
                View source
              </a>
            </div>

            <p v-if="resultSource" class="mt-3 text-xs text-gray-400">
              Source: {{ resultSource.label
              }}{{ result.page ? `, page ${result.page}` : "" }}
            </p>

            <!-- Detailed Annotations -->
            <transition
              enter-active-class="transition-all duration-500 ease-out"
              enter-from-class="opacity-0 max-h-0"
              enter-to-class="opacity-100 max-h-96"
              leave-active-class="transition-all duration-300 ease-in"
              leave-from-class="opacity-100 max-h-96"
              leave-to-class="opacity-0 max-h-0"
            >
              <div
                v-show="showDetails[index]"
                class="mt-6 space-y-4 overflow-hidden"
              >
                <h4 class="text-lg font-medium text-gray-300">
                  Detailed Corrections
                </h4>
                <div class="space-y-3 max-h-80 overflow-y-auto">
                  <div
                    v-for="(
                      annotation, annotationIndex
                    ) in result.annotation_list"
                    :key="annotationIndex"
                    class="glass-card p-4 rounded-lg"
                  >
                    <div class="grid md:grid-cols-2 gap-4 mb-3">
                      <div>
                        <h5 class="text-sm font-medium text-red-400 mb-2">
                          Original:
                        </h5>
                        <p
                          class="text-gray-300 text-sm bg-red-900/20 p-2 rounded border-l-2 border-red-400"
                        >
                          {{ annotation.original_text || "(no text)" }}
                        </p>
                      </div>
                      <div>
                        <h5 class="text-sm font-medium text-emerald-400 mb-2">
                          Corrected:
                        </h5>
                        <p
                          class="text-white text-sm bg-emerald-900/20 p-2 rounded border-l-2 border-emerald-400"
                        >
                          {{ annotation.corrected_text }}
                        </p>
                      </div>
                    </div>
                    <div>
                      <h5 class="text-sm font-medium text-gray-400 mb-2">
                        Explanation:
                      </h5>
                      <p class="text-gray-300 text-sm leading-relaxed">
                        {{ annotation.comments }}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </div>

    <footer class="relative z-10 text-center text-xs text-gray-500 px-4 pb-8">
      © 2026 Jackson Lawrence. All rights reserved. Licensed for viewing only.
      No use without written permission.
    </footer>

    <!-- Demo mode badge -->
    <div class="demo-badge fixed bottom-4 left-4 z-40 flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-semibold bg-amber-400/15 text-amber-300 border border-amber-400/40 backdrop-blur">
      <span class="relative flex w-2 h-2">
        <span class="absolute inline-flex w-full h-full rounded-full bg-amber-300 opacity-75 animate-ping"></span>
        <span class="relative inline-flex w-2 h-2 rounded-full bg-amber-400"></span>
      </span>
      Demo mode
    </div>

    <GuidedTour :steps="tourSteps" @finish="finishTour" />

    <!-- Toast Notification -->
    <transition
      enter-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 translate-y-full"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition-all duration-300 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 translate-y-full"
    >
      <div
        v-if="toast.show"
        :class="[
          'fixed bottom-6 right-6 glass-card p-4 rounded-lg shadow-lg z-50',
          toast.type === 'success' ? 'border-emerald-400' : 'border-red-400',
        ]"
      >
        <div class="flex items-center gap-3">
          <svg
            v-if="toast.type === 'success'"
            class="w-5 h-5 text-emerald-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M5 13l4 4L19 7"
            />
          </svg>
          <svg
            v-else
            class="w-5 h-5 text-red-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
          <span class="text-white">{{ toast.message }}</span>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { ref, reactive, computed, watch, nextTick } from "vue";
import * as api from "./api/proofread.js";
import GuidedTour from "./components/GuidedTour.vue";

export default {
  name: "AIProofreadingApp",
  components: { GuidedTour },
  setup() {
    // Reactive data
    const activeMode = ref("text");
    const selectedLanguage = ref("indonesian");
    const textInput = ref("");
    const selectedFile = ref(null);
    const selectedScenario = ref(null);
    const resultSource = ref(null);
    const isLoading = ref(false);
    const results = ref([]);
    const showDetails = ref({});

    const toast = reactive({
      show: false,
      message: "",
      type: "success",
    });

    const modes = [
      { id: "text", label: "Text Input" },
      { id: "document", label: "Document Upload" },
    ];

    // Demo scenarios for the current mode + language
    const scenarios = computed(() =>
      api.getScenarios(activeMode.value, selectedLanguage.value)
    );

    // Methods
    const showToast = (message, type = "success") => {
      toast.message = message;
      toast.type = type;
      toast.show = true;
      setTimeout(() => {
        toast.show = false;
      }, 3000);
    };

    const selectScenario = (scenario) => {
      selectedScenario.value = scenario;
      if (scenario.mode === "text") {
        textInput.value = scenario.input;
      } else {
        selectedFile.value = { name: scenario.label, url: scenario.input };
      }
    };

    const resetDemo = () => {
      selectedScenario.value = null;
      textInput.value = "";
      selectedFile.value = null;
      results.value = [];
      resultSource.value = null;
      showDetails.value = {};
    };

    // Changing mode or language invalidates the selected example
    watch([activeMode, selectedLanguage], resetDemo);

    const proofreadText = async () => {
      if (!textInput.value.trim()) return;

      isLoading.value = true;
      try {
        const data = await api.proofreadText(selectedScenario.value.id);

        if (data.status === "PROOF-OK") {
          results.value = data.response;
          resultSource.value = selectedScenario.value.source;
          showToast("Text proofread successfully!");
        } else {
          throw new Error(data.message || "Failed to proofread text");
        }
      } catch (error) {
        console.error("Error proofreading text:", error);
        showToast("Failed to proofread text. Please try again.", "error");
      } finally {
        isLoading.value = false;
      }
    };

    const proofreadDocument = async () => {
      if (!selectedFile.value) return;

      isLoading.value = true;
      try {
        const data = await api.proofreadDocument(selectedScenario.value.id);

        if (data.status === "PROOF-OK") {
          // Flatten the results from document response
          results.value = data.response.flatMap((item) => item.result || []);
          resultSource.value = selectedScenario.value.source;
          showToast("Document proofread successfully!");
        } else {
          throw new Error(data.message || "Failed to proofread document");
        }
      } catch (error) {
        console.error("Error proofreading document:", error);
        showToast("Failed to proofread document. Please try again.", "error");
      } finally {
        isLoading.value = false;
      }
    };

    // Replaces the original XLSX-on-Cloudinary export: same columns, built locally.
    const downloadReport = () => {
      const cell = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
      const rows = [["Original", "Corrected", "Summary", "Annotations"]];
      for (const res of results.value) {
        const annotations = res.annotation_list
          .map(
            (a) =>
              `Original: ${a.original_text} | Corrected: ${a.corrected_text} | Comment: ${a.comments}`
          )
          .join("\n");
        rows.push([res.original_text, res.edited_text, res.condensed_summary, annotations]);
      }
      const csv = "﻿" + rows.map((r) => r.map(cell).join(",")).join("\r\n");
      const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "proofreading-report.csv";
      link.click();
      URL.revokeObjectURL(url);
    };

    const toggleDetails = (index) => {
      showDetails.value[index] = !showDetails.value[index];
    };

    const copyToClipboard = async (text) => {
      try {
        await navigator.clipboard.writeText(text);
        showToast("Text copied to clipboard!");
      } catch (error) {
        console.error("Failed to copy text:", error);
        showToast("Failed to copy text", "error");
      }
    };

    // Guided demo tour, shown on every page load. Each step prepares the
    // page state it explains, so the visitor sees the real flow happen.
    const useScenario = async (mode, language, id) => {
      activeMode.value = mode;
      selectedLanguage.value = language;
      await nextTick(); // let the mode/language watcher run first
      resetDemo();
      if (id) selectScenario(api.getScenarios(mode, language).find((s) => s.id === id));
    };

    const finishTour = async () => {
      activeMode.value = "text";
      selectedLanguage.value = "indonesian";
      await nextTick();
      resetDemo();
      window.scrollTo({ top: 0, behavior: "smooth" });
    };

    const tourSteps = [
      {
        title: "Welcome to AI Proofreading",
        text: "This app checks grammar, sentence structure, punctuation and capitalization in English and Indonesian, then explains every correction. This quick tour walks you through a full proofreading run.",
      },
      {
        target: "modes",
        title: "Two ways to proofread",
        text: "Text Input proofreads a pasted paragraph. Document Upload proofreads a whole PDF, paragraph by paragraph. We start with Text Input.",
        before: async () => { activeMode.value = "text"; },
      },
      {
        target: "language",
        title: "Pick the language",
        text: "Each language has its own proofreading rules. We switched it to English for this example.",
        before: async () => { await useScenario("text", "english", null); },
      },
      {
        target: "chips",
        title: "Choose a sample text",
        text: "In demo mode you pick a prepared sample instead of typing. We selected “Rainy day sale”, a paragraph full of tense, capitalization and punctuation mistakes.",
        before: async () => { await useScenario("text", "english", "en-1"); },
      },
      {
        target: "run",
        title: "Run the proofreader",
        text: "This button sends the text to the proofreading engine. Press Next and we will run it for you.",
        before: async () => { await useScenario("text", "english", "en-1"); },
      },
      {
        target: "results",
        title: "Original vs. corrected",
        text: "The result shows your original text next to the corrected version, plus a one-line summary of the paragraph.",
        before: async () => {
          await useScenario("text", "english", "en-1");
          await proofreadText();
        },
      },
      {
        target: "actions",
        title: "See every correction",
        text: "Show Details lists each change with the original words, the fix and the reason. You can also copy the result or download a CSV report.",
        before: async () => {
          if (!results.value.length) {
            await useScenario("text", "english", "en-1");
            await proofreadText();
          }
          showDetails.value = { 0: true };
        },
      },
      {
        target: "preview",
        title: "Proofread a whole document",
        text: "Now Document Upload. We picked a real two-page Indonesian test PDF written in very informal language. You can preview it right here.",
        before: async () => {
          await useScenario("document", "indonesian", "doc-id-2");
        },
      },
      {
        target: "results",
        title: "Results per paragraph",
        text: "Each paragraph of the document gets its own result card (scroll down after the tour to see all four), rewritten into standard Indonesian. View source opens the PDF on the exact page the paragraph came from.",
        before: async () => {
          await useScenario("document", "indonesian", "doc-id-2");
          await proofreadDocument();
        },
      },
      {
        target: "reset",
        title: "Your turn",
        text: "Reset demo clears everything. Try the other samples in both modes and languages. Enjoy!",
      },
    ];

    return {
      tourSteps,
      finishTour,
      activeMode,
      selectedLanguage,
      textInput,
      selectedFile,
      selectedScenario,
      resultSource,
      scenarios,
      isLoading,
      results,
      showDetails,
      toast,
      modes,
      selectScenario,
      resetDemo,
      proofreadText,
      proofreadDocument,
      downloadReport,
      toggleDetails,
      copyToClipboard,
    };
  },
};
</script>

<style scoped>
.demo-badge {
  animation: demo-badge-float 3s ease-in-out infinite;
}

@keyframes demo-badge-float {
  0%, 100% { transform: translateY(0); box-shadow: 0 0 0 rgba(251, 191, 36, 0); }
  50% { transform: translateY(-4px); box-shadow: 0 6px 18px rgba(251, 191, 36, 0.25); }
}

.glass-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.glass-input {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  color: white;
  transition: all 0.3s ease;
  font-size: 0.875rem;
}

.glass-input:focus {
  outline: none;
  border-color: #10b981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2);
}

.glass-input::placeholder {
  color: rgba(255, 255, 255, 0.5);
}

.btn-primary {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 0.5rem;
  border: none;
  font-weight: 600;
  transition: all 0.3s ease;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 2.75rem;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  font-weight: 500;
  transition: all 0.3s ease;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.15);
  transform: translateY(-1px);
}

@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slide-up {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in {
  animation: fade-in 0.8s ease-out;
}

.animate-slide-up {
  animation: slide-up 0.6s ease-out forwards;
}

/* Scrollbar styling */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: rgba(16, 185, 129, 0.5);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: rgba(16, 185, 129, 0.7);
}
</style>
