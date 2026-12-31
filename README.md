# Blank Meeting: Voice

A practice meeting in office Japanese. Two colleagues talk, the meeting waits, and you **say** your reply. AI listens, tells you how it landed, and shows a more natural way to say it.

![Two screens: a yellow Ask button while a colleague talks, and a green Speak button on your turn](docs/ask-and-speak.png)

- **Speak on your turn**, in your own words. The facts you need are on the screen.
- **Ask at any moment.** もう一度お願いします brings the line again, ゆっくりお願いします brings it slower, 〜って何ですか explains a word in English.
- **Review at the end:** what you said, a more natural way, and the best reply. You can hear the whole meeting with your own voice in it.
- One page and a few small server files. No framework, no build step, no database.

To try the idea without speaking, open the free tapping version: https://blank-meeting.vercel.app

## Set up your own

1. **Fork** this repository.
2. Get a free API key from [Groq](https://console.groq.com/keys) or [Google AI Studio](https://aistudio.google.com/apikey). One is enough. With both, the second takes over when the first is slow or at its limit.
3. In [Vercel](https://vercel.com/new), import your fork. Choose no framework, and change nothing else.
4. Add two settings under Environment Variables, then deploy:

| Name | Value |
| :- | :- |
| `SPEAK_PASSCODE` | A word of your own, at least 12 characters. Your learners type it once |
| `GROQ_API_KEY` or `GEMINI_API_KEY` | The key from step 2 |

Open the site, press Start, and tap the microphone. Without these settings the site still works, by tapping one of four replies.

**Try it on your computer first:** `node maker/speak_local.js`, then open http://localhost:8124. The passcode is `test`. The AI is a stand-in there, so it needs no key and always answers the same.

## How it works

![The browser records a reply and sends it to your server. One model writes it down, a second one judges it, and the result goes back to the learner. Groq is asked first, Gemini is the backup, GPT is optional](docs/architecture.png)

1. The browser records one short reply. The microphone stops by itself after the last word, or when you tap.
2. `api/speak.js` checks the passcode. The API key stays on the server and never reaches the browser.
3. One model writes the reply down. A simple request such as もう一度お願いします ends here and brings the line again.
4. A language model compares the words with the task, the notes and the sample replies. It answers with best, nice, wrong or unclear, one short note, and a more natural sentence.

`api/_engines.js` asks the services in order. If one has not answered after about two seconds, the next is asked as well and the faster answer wins. If one is at its limit, the next takes over.

| Order | Listens | Judges |
| :- | :- | :- |
| 1 Groq | `whisper-large-v3`, `whisper-large-v3-turbo` | `gpt-oss-120b` |
| 2 Gemini | `gemini-3.5-flash-lite`, `gemini-3.8-flash` | the same |
| 3 GPT | `gpt-transcribe` | `gpt-6.1-terra` |

Models and prices change. If a name stops working, change it in `api/_engines.js`.

## Make it yours

| To change | Edit |
| :- | :- |
| A meeting | `public/days/DATE.json`: the lines, four replies for each turn, and where each line starts and ends in `DATE.mp3`. The list of meetings is `public/days.json` |
| The facts the learner sees | `maker/notes.py`, then run it. It writes `public/notes.json` |
| How strict the judge is | `RULES` in `api/speak.js` |
| The order of the services | The setting `ENGINES`, for example `gemini,groq,gpt` |
| Posting the certificate to LinkedIn | Works through LinkedIn's own window. To post directly, make a LinkedIn app and add `LINKEDIN_CLIENT_ID` and `LINKEDIN_CLIENT_SECRET` in Vercel, see `api/linkedin.js` |
| Name, colours and people | `public/index.html`. The certificate `public/cert.png` carries the name Blank Meeting, so replace it too |

**Record a new meeting:** on Linux with node, python3 and ffmpeg, run `bash maker/setup.sh` once (about 1.2 GB). Write `maker/cases/NAME.py` in the shape of `maker/cases/asakai.py`. Then, in `maker/`, `python3 add_day.py NAME DATE` records every line with free voices and checks the pronunciation. On a `vercel.app` address a meeting shows when its date begins in Japan.

**Another language or topic:** the rules, the spoken requests and the listening language are written for Japanese, in `api/speak.js` and `api/_engines.js`. Change them there.

**Test:** `node maker/engines_test.js` checks the switching between services. No key needed.

## Before you share it

- **Cost:** everybody with the passcode uses your key, and there is no limit per person. Set a spending limit at the service.
- **Privacy:** recordings go to the service you choose. This code stores neither the sound nor the words. Services may use data from free plans, so read their terms and change `public/privacy.html` to fit your site.
- **Hosting:** Vercel's free plan is for non-commercial use.
- **Search engines:** `vercel.json` asks them not to list the site. Remove that line if you want to be found.
- **Never put a key into the code.** `.env.example` holds the names only.

## Limits

It has been tried on a laptop, not yet on a real phone. The AI can mishear a word or judge wrongly. Use it to practise, not as an exam.

The people and the meetings are invented, and the voices are AI generated with [Supertonic](https://github.com/supertone-inc/supertonic). The code was written with Claude.

## Licence

[MIT](LICENSE). Use it, change it and share it. If you build something with it, open an issue and show it.
