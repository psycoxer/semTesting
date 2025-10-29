// ui_tests.js
import puppeteer from "puppeteer";

const BASE_URL = "file://" + process.cwd() + "/ui.html"; // Adjust filename if different
const API_BASE = "http://127.0.0.1:8000"; // Make sure FastAPI server is running here

async function delay(ms) {
    return new Promise((res) => setTimeout(res, ms));
}

async function runTests() {
    const browser = await puppeteer.launch({ headless: true });
    const page = await browser.newPage();
    console.log("Opening UI...");
    await page.goto(BASE_URL);

    const results = [];

    async function test(name, fn) {
        try {
            await fn();
            results.push({ name, status: "✅ PASS" });
        } catch (e) {
            results.push({ name, status: "❌ FAIL", error: e.message });
        }
    }

    // ---- TEST CASES ----

    await test("1. Create a student", async () => {
        await page.evaluate(async (API_BASE) => {
            await fetch(`${API_BASE}/students`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ id: 1, name: "Alice" }),
            });
        }, API_BASE);
        await delay(300);
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/students/1`);
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to create student");
    });

    await test("2. Prevent duplicate student", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/students`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ id: 1, name: "Alice" }),
            });
            return r.status;
        }, API_BASE);
        if (res !== 400) throw new Error("Duplicate student not rejected");
    });

    await test("3. Update student", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/students/1`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ id: 1, name: "Alice Updated" }),
            });
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to update student");
    });

    await test("4. Get updated student", async () => {
        const student = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/students/1`);
            return await r.json();
        }, API_BASE);
        if (student.name !== "Alice Updated")
            throw new Error("Update not reflected");
    });

    await test("5. Create certificate", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/certificates`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    id: 100,
                    student_id: 1,
                    title: "Python",
                    issuer: "Coursera",
                }),
            });
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to create certificate");
    });

    await test("6. Prevent duplicate certificate", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/certificates`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    id: 100,
                    student_id: 1,
                    title: "Python",
                    issuer: "Coursera",
                }),
            });
            return r.status;
        }, API_BASE);
        if (res !== 400) throw new Error("Duplicate certificate not rejected");
    });

    await test("7. Get certificate", async () => {
        const cert = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/certificates/100`);
            return await r.json();
        }, API_BASE);
        if (cert.title !== "Python")
            throw new Error("Certificate fetch failed");
    });

    await test("8. Update certificate", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/certificates/100`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    id: 100,
                    student_id: 1,
                    title: "Advanced Python",
                    issuer: "Udemy",
                }),
            });
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to update certificate");
    });

    await test("9. Delete certificate", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/certificates/100`, {
                method: "DELETE",
            });
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to delete certificate");
    });

    await test("10. Delete student", async () => {
        const res = await page.evaluate(async (API_BASE) => {
            const r = await fetch(`${API_BASE}/students/1`, {
                method: "DELETE",
            });
            return r.status;
        }, API_BASE);
        if (res !== 200) throw new Error("Failed to delete student");
    });

    // ---- RESULTS ----
    console.table(results);
    await browser.close();
}

runTests();
