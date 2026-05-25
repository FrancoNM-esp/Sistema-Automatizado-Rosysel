async function consultarDocumento({ tipo, numero, onSuccess, onError }) {
    try {
        const response = await fetch("/api/documento/consultar", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ tipo, numero })
        });

        const data = await response.json();

        if (!response.ok || !data.ok) {
            if (onError) onError(data.mensaje || "No se pudo consultar el documento.");
            return;
        }

        if (onSuccess) onSuccess(data.data);

    } catch (error) {
        if (onError) onError("Error de conexión con el servidor.");
    }
}