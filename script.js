async function castVote(itemId, button) {
    const message = document.getElementById("message");
    button.disabled = true;
    button.textContent = "Submitting...";

    try {
        const response = await fetch(`/vote/${itemId}`, { method: "POST" });
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Could not submit your vote.");
        }

        document.getElementById(`count-${itemId}`).textContent = data.votes;
        document.getElementById("total-votes").textContent = data.total;

        // Refresh every option's percentage using the latest counts.
        const ids = [1, 2, 3, 4];
        for (const id of ids) {
            const count = Number(document.getElementById(`count-${id}`).textContent);
            const percent = data.total ? (count / data.total) * 100 : 0;
            document.getElementById(`percent-${id}`).textContent = `${Math.round(percent)}%`;
            document.getElementById(`bar-${id}`).style.width = `${percent}%`;
        }

        message.textContent = "Your vote has been recorded successfully!";
    } catch (error) {
        message.textContent = error.message;
        message.style.color = "#c24141";
    } finally {
        button.disabled = false;
        button.innerHTML = `Vote for ${document.querySelector(`#card-${itemId} h3`).textContent} <span>→</span>`;
    }
}
