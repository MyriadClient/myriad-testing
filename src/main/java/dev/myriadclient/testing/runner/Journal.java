package dev.myriadclient.testing.runner;

import com.google.gson.JsonObject;
import dev.myriadclient.api.Myriad;
import dev.myriadclient.api.module.Module;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Every module as it was before a test, put back after it whatever the test did or wherever it failed: its settings and
 * whether it was on. Tests change settings freely and never clean up after themselves. Render thread only.
 */
public final class Journal {
	private record State(boolean enabled, JsonObject settings) {
	}

	private final Map<Module, State> before = new LinkedHashMap<>();

	/** Remembers every module as it is now. */
	public void snapshot() {
		before.clear();
		for (Module m : Myriad.modules()) before.put(m, new State(m.isEnabled() || m.isSuspended(), m.settings.toJson()));
	}

	/** Clear pending choices too, so releasing a suspension cannot revive a module during setup. */
	public void disableAll() {
		for (Module m : before.keySet()) m.setEnabledSilently(false);
	}

	/** Restore every setting before any onEnable reads another module's state. */
	public void restore() {
		try {
			disableAll();
			before.forEach((module, state) -> module.settings.fromJson(state.settings()));
			before.forEach((module, state) -> {
				if (state.enabled()) module.setEnabledSilently(true);
			});
		} finally {
			before.clear();
		}
	}
}
