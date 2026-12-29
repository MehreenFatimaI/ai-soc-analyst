import type { Metadata } from "next";
import { Article } from "@/components/site/article";

export const metadata: Metadata = { title: "Privacy policy" };

export default function PrivacyPage() {
  return (
    <Article
      eyebrow="Your data"
      title="Privacy policy"
      intro="This page describes the website as it works today, on 30 December 2026."
    >
      <h2>What this website collects</h2>
      <p>
        You can use the website without an account. It sets no cookies of its own and uses no advertising or analytics
        scripts. The live demo shows a sample log made for testing.
      </p>
      <h2>Logs you upload</h2>
      <p>
        A log you upload on the Analyze logs page is sent to our analysis service and checked in memory. Without a login
        it is not saved, and the result disappears when you close or reload the page. It is not sent to an AI
        model.
      </p>
      <p>
        If you are logged in, the original log file and its result are saved in your history, in private storage at
        Supabase in Ireland. Other users cannot open them. They stay there until you delete them on the History page.
      </p>
      <p>
        When you analyze a log on your dashboard, or ask about an alert there, details of the alerts are sent to the AI
        providers offered on that page, such as Groq, Google Gemini, NVIDIA, Mistral and OpenRouter. This includes IP addresses, user names, a
        few log lines and your question. Passwords and keys that match known patterns are masked first. The whole file is
        never sent. The AI reviews are saved with your result, and so are
        the actions you approve or reject.
      </p>
      <h2>Your account</h2>
      <p>
        If you create an account, your name, email address and password are stored by Supabase in Ireland. The password
        is stored in a scrambled form that we cannot read. We use your email only to confirm your account and to reset
        your password. Your browser keeps you logged in until you close the tab, or longer if you choose “Remember me”.
      </p>
      <h2>Hosting</h2>
      <p>
        The website is hosted by Vercel. Like any web host, Vercel processes technical data such as your IP address in
        order to deliver the pages.
      </p>
      <h2>Changes</h2>
      <p>This page is updated when the way the website handles your data changes.</p>
    </Article>
  );
}
