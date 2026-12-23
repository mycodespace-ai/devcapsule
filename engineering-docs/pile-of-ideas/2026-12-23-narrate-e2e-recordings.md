# Add optional narration to recorded end-to-end tests

From: Costin Cozianu, 2026-12-23, after trying Google speech synthesis for a Romanian course.

Let a test author attach a sentence to a recorded step. DevCapsule could
synthesize those sentences with Google's Gemini text-to-speech model and
align them with the step timestamps in the exported video. For example, as
a test opens a saved project, the viewer could hear “The saved project
reopens with the same settings.” That tells the viewer what to look for
during a sequence of clicks.

The course trial used Gemini 2.5 Pro TTS through the Google Cloud
Text-to-Speech API, with the Kore voice and a short direction about pacing.
The Romanian result was clear enough for the course. A first experiment
could narrate one existing E2E recording with the same service and check
whether each explanation lands while its result is still visible.
