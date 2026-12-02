<template>
  <div v-if="open" class="fixed inset-0 z-[100]">
    <!-- Click blocker: the tour drives the page while it is open -->
    <div
      class="absolute inset-0"
      :class="rect ? '' : 'bg-black/70'"
    ></div>

    <!-- Spotlight around the current target -->
    <div
      v-if="rect"
      class="tour-spotlight"
      :style="{
        top: `${rect.top - 8}px`,
        left: `${rect.left - 8}px`,
        width: `${rect.width + 16}px`,
        height: `${rect.height + 16}px`,
      }"
    ></div>

    <!-- Step card -->
    <transition name="tour-card" mode="out-in">
      <div
        :key="index"
        class="tour-card"
        :style="cardStyle"
        role="dialog"
        aria-modal="true"
        :aria-label="step.title"
      >
        <div class="flex items-center justify-between mb-3">
          <span class="text-xs font-semibold text-emerald-400">
            Step {{ index + 1 }} of {{ steps.length }}
          </span>
          <button
            @click="finish"
            class="text-xs text-gray-400 hover:text-white cursor-pointer"
          >
            Skip tour
          </button>
        </div>
        <h3 class="text-lg font-semibold text-white mb-2">{{ step.title }}</h3>
        <p class="text-sm text-gray-300 leading-relaxed">{{ step.text }}</p>

        <div class="flex gap-1.5 mt-4">
          <span
            v-for="(_, i) in steps"
            :key="i"
            :class="[
              'h-1.5 rounded-full transition-all duration-300',
              i === index ? 'w-6 bg-emerald-400' : 'w-1.5 bg-white/25',
            ]"
          ></span>
        </div>

        <div class="flex justify-between items-center mt-4">
          <button
            v-if="index > 0"
            @click="go(index - 1)"
            :disabled="busy"
            class="tour-btn-secondary"
          >
            Back
          </button>
          <span v-else></span>
          <button @click="next" :disabled="busy" class="tour-btn-primary">
            <span v-if="busy" class="flex items-center gap-2">
              <span
                class="animate-spin w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full"
              ></span>
              Working...
            </span>
            <span v-else>{{ index === steps.length - 1 ? "Finish" : "Next" }}</span>
          </button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { ref, computed, nextTick, onMounted, onBeforeUnmount } from "vue";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const CARD_WIDTH = 360;
const CARD_HEIGHT = 300;

export default {
  name: "GuidedTour",
  props: {
    // [{ title, text, target?: data-tour name, before?: async () => void }]
    steps: { type: Array, required: true },
  },
  emits: ["finish"],
  setup(props, { emit }) {
    const open = ref(true);
    const index = ref(0);
    const busy = ref(false);
    const rect = ref(null);
    let targetEl = null;
    let timer = null;

    const step = computed(() => props.steps[index.value]);

    const measure = () => {
      if (!targetEl) {
        rect.value = null;
        return;
      }
      const r = targetEl.getBoundingClientRect();
      // Clip very tall targets to the visible area
      const top = Math.max(r.top, 8);
      const bottom = Math.min(r.bottom, window.innerHeight - 8);
      rect.value = { top, left: r.left, width: r.width, height: Math.max(bottom - top, 0) };
    };

    const go = async (i) => {
      busy.value = true;
      index.value = i;
      const s = props.steps[i];
      if (s.before) await s.before();
      await nextTick();
      await sleep(80);
      targetEl = s.target ? document.querySelector(`[data-tour="${s.target}"]`) : null;
      if (targetEl) {
        // Scroll so the target and the step card below it fit on screen together
        const r = targetEl.getBoundingClientRect();
        const needed = r.height + CARD_HEIGHT + 40;
        const desiredTop = Math.max(16, (window.innerHeight - needed) / 2);
        window.scrollBy({ top: r.top - desiredTop, behavior: "instant" });
        await sleep(150);
      } else {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
      measure();
      busy.value = false;
    };

    const finish = () => {
      open.value = false;
      clearInterval(timer);
      document.body.style.paddingBottom = "";
      emit("finish");
    };

    const next = () => {
      if (index.value === props.steps.length - 1) finish();
      else go(index.value + 1);
    };

    const cardStyle = computed(() => {
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const width = Math.min(CARD_WIDTH, vw - 32);
      if (!rect.value) {
        return { width: `${width}px`, top: "50%", left: "50%", transform: "translate(-50%, -50%)" };
      }
      const left = Math.min(Math.max(rect.value.left, 16), vw - width - 16);
      const below = rect.value.top + rect.value.height + 20;
      if (below + CARD_HEIGHT < vh) return { width: `${width}px`, left: `${left}px`, top: `${below}px` };
      if (rect.value.top - 20 - CARD_HEIGHT > 0)
        return { width: `${width}px`, left: `${left}px`, bottom: `${vh - rect.value.top + 20}px` };
      return { width: `${width}px`, left: `${vw - width - 16}px`, bottom: "16px" };
    });

    const onKey = (e) => {
      if (!open.value || busy.value) return;
      if (e.key === "Escape") finish();
      else if (e.key === "ArrowRight") next();
      else if (e.key === "ArrowLeft" && index.value > 0) go(index.value - 1);
    };

    onMounted(() => {
      window.addEventListener("resize", measure);
      window.addEventListener("scroll", measure, true);
      window.addEventListener("keydown", onKey);
      // Targets can move while they animate in, so keep the spotlight in sync
      // Extra room so targets near the page bottom can scroll up above the card
      document.body.style.paddingBottom = "60vh";
      timer = setInterval(() => { if (!busy.value) measure(); }, 200);
      go(0);
    });
    onBeforeUnmount(() => {
      window.removeEventListener("resize", measure);
      window.removeEventListener("scroll", measure, true);
      window.removeEventListener("keydown", onKey);
      clearInterval(timer);
    });

    return { open, index, busy, rect, step, cardStyle, go, next, finish };
  },
};
</script>

<style scoped>
.tour-spotlight {
  position: fixed;
  border-radius: 14px;
  border: 2px solid #34d399;
  box-shadow: 0 0 0 9999px rgba(0, 0, 0, 0.7), 0 0 24px rgba(52, 211, 153, 0.6);
  transition: all 0.4s ease;
  pointer-events: none;
}
.tour-card {
  position: fixed;
  background: rgba(15, 23, 42, 0.97);
  border: 1px solid rgba(52, 211, 153, 0.4);
  border-radius: 16px;
  padding: 1.25rem;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
}
.tour-btn-primary,
.tour-btn-secondary {
  padding: 0.5rem 1.1rem;
  border-radius: 0.5rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}
.tour-btn-primary {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
}
.tour-btn-secondary {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}
.tour-btn-primary:disabled,
.tour-btn-secondary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.tour-card-enter-active,
.tour-card-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.tour-card-enter-from,
.tour-card-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
