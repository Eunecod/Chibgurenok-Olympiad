import { onBeforeUnmount, ref } from "vue";

/**
 * Обратный отсчёт по абсолютному времени окончания, а не по счётчику секунд:
 * в фоновых вкладках таймеры замедляются, но время считается верно.
 */
export function useCountdown(onExpire) {
  const remaining = ref(0);
  let endsAt = 0;
  let timer = null;
  let expired = false;

  function tick() {
    remaining.value = Math.max(0, Math.ceil((endsAt - Date.now()) / 1000));
    if (remaining.value === 0 && !expired) {
      expired = true;
      stop();
      onExpire?.();
    }
  }

  function start(seconds) {
    stop();
    expired = false;
    endsAt = Date.now() + seconds * 1000;
    tick();
    if (!expired) {
      timer = setInterval(tick, 250);
      document.addEventListener("visibilitychange", tick);
    }
  }

  function stop() {
    clearInterval(timer);
    timer = null;
    document.removeEventListener("visibilitychange", tick);
  }

  onBeforeUnmount(stop);

  return { remaining, start, stop };
}
