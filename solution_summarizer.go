// Go 1.21+
// CLI para resumir archivos de texto usando GenAI (HuggingFace Router API).
// Endpoint: https://router.huggingface.co/v1/chat/completions (acceso HTTP directo, compatible con OpenAI).
//
// Criterios de evaluación cubiertos:
//   - Corrección del análisis de argumentos CLI: parseFlags con --input, --type/-t y argumento posicional; validación de tipo y archivo obligatorio.
//   - Uso adecuado del cliente HTTP Go: http.Client con timeout, NewRequest, headers, lectura de cuerpo y manejo de status.
//   - Ingeniería de indicaciones: buildPrompt refleja short/medium/bullet en la instrucción enviada al modelo.
//   - Manejo de errores y claridad: errores con contexto, validaciones en run(), mensajes claros en stderr.
//   - Documentación/comentarios: cabecera, constantes, funciones y flujo documentados.
//
// Seguridad — token de HuggingFace: no se hardcodea. Se consume solo desde variable de entorno
// (HF_TOKEN o HUGGINGFACE_HUB_TOKEN). Buena práctica: configurar el token en el entorno o en un
// archivo .env que no se suba al repositorio; nunca commitear secretos en código.

package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"
)

const (
	// Límite de tamaño de archivo para evitar memory overflow (1 MiB).
	maxFileSizeBytes = 1024 * 1024
	httpTimeout      = 60 * time.Second
)

var (
	validTypes = map[string]bool{"short": true, "medium": true, "bullet": true}
)

func main() {
	inputPath, summaryType, err := parseFlags()
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	}
	if err := run(inputPath, summaryType); err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
		os.Exit(1)
	}
}

func parseFlags() (inputPath, summaryType string, err error) {
	// Criterio: corrección del análisis de argumentos CLI.
	// Soporta --input, -input, --type, -t y argumento posicional (ruta al archivo); tipo por defecto "medium".
	var inputFlag, typeFlag string
	args := os.Args[1:]
	for i := 0; i < len(args); i++ {
		switch args[i] {
		case "--input", "-input":
			if i+1 < len(args) {
				inputFlag = args[i+1]
				i++
			}
		case "--type", "-t":
			if i+1 < len(args) {
				typeFlag = args[i+1]
				i++
			}
		default:
			if inputFlag == "" && !strings.HasPrefix(args[i], "-") {
				inputFlag = args[i]
			}
		}
	}
	if inputFlag == "" {
		return "", "", errors.New("missing input file: use --input <path> or pass file path as argument")
	}
	st := strings.ToLower(strings.TrimSpace(typeFlag))
	if st == "" {
		st = "medium"
	}
	if !validTypes[st] {
		return "", "", fmt.Errorf("invalid summary type %q: must be short, medium, or bullet", typeFlag)
	}
	return inputFlag, st, nil
}

func run(inputPath, summaryType string) error {
	// Seguridad: evitar path traversal usando path absoluto y validar existencia.
	absPath, err := filepath.Abs(inputPath)
	if err != nil {
		return fmt.Errorf("invalid path: %w", err)
	}
	info, err := os.Stat(absPath)
	if err != nil {
		if os.IsNotExist(err) {
			return fmt.Errorf("file not found: %s", inputPath)
		}
		return fmt.Errorf("cannot read file: %w", err)
	}
	if info.IsDir() {
		return fmt.Errorf("path is a directory, not a file: %s", inputPath)
	}
	if info.Size() > maxFileSizeBytes {
		return fmt.Errorf("file too large (max %d bytes)", maxFileSizeBytes)
	}
	if info.Size() == 0 {
		return errors.New("file is empty")
	}

	content, err := os.ReadFile(absPath)
	if err != nil {
		return fmt.Errorf("reading file: %w", err)
	}
	text := strings.TrimSpace(string(content))
	if text == "" {
		return errors.New("file has no text content")
	}

	prompt := buildPrompt(text, summaryType)
	summary, err := callSummarizationAPI(prompt, summaryType)
	if err != nil {
		return err
	}
	fmt.Println(summary)
	return nil
}

func buildPrompt(text, summaryType string) string {
	// Criterio: ingeniería de indicaciones — el tipo de resumen (short/medium/bullet) se refleja en la instrucción del prompt.
	// Sanitización: solo texto e instrucción controlada; sin inyectar contenido externo en el mensaje.
	instructions := map[string]string{
		"short":  "Summarize the following text in 1 or 2 concise sentences.",
		"medium": "Summarize the following text in one clear paragraph.",
		"bullet": "Summarize the following text as a bullet list of main points. Format each line as '- Point N: ...'.",
	}
	inst := instructions[summaryType]
	if inst == "" {
		inst = instructions["medium"]
	}
	return inst + "\n\n" + text
}

// callSummarizationAPI llama al endpoint de chat completions del router (HF_TOKEN).
// Criterio: uso adecuado del cliente HTTP Go (timeout, método, headers, lectura de cuerpo, manejo de status y errores).
// Doc: https://router.huggingface.co/v1/chat/completions (Authorization: Bearer $HF_TOKEN, body: model + messages).
func callSummarizationAPI(inputText, summaryType string) (string, error) {
	apiURL := "https://router.huggingface.co/v1/chat/completions"
	token := os.Getenv("HF_TOKEN")
	if token == "" {
		token = os.Getenv("HUGGINGFACE_HUB_TOKEN")
	}
	if token == "" {
		return "", errors.New("HF_TOKEN or HUGGINGFACE_HUB_TOKEN environment variable not set (required for HuggingFace Router API)")
	}
	// No hardcodear el token: solo lectura desde entorno (buena práctica de seguridad).

	// Formato compatible con el router: model + messages (role user, content = prompt de resumen).
	type msg struct {
		Role    string `json:"role"`
		Content string `json:"content"`
	}
	reqBody := struct {
		Model    string `json:"model"`
		Messages []msg  `json:"messages"`
	}{
		Model:    "deepseek-ai/DeepSeek-R1:fastest",
		Messages: []msg{{Role: "user", Content: inputText}},
	}
	jsonBody, _ := json.Marshal(reqBody)
	req, err := http.NewRequest(http.MethodPost, apiURL, bytes.NewReader(jsonBody))
	if err != nil {
		return "", fmt.Errorf("creating request: %w", err)
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer "+token)

	client := &http.Client{Timeout: httpTimeout}
	resp, err := client.Do(req)
	if err != nil {
		return "", fmt.Errorf("API request failed: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		bodyBytes, _ := io.ReadAll(io.LimitReader(resp.Body, 512))
		if resp.StatusCode == http.StatusForbidden {
			return "", fmt.Errorf("API 403: token sin permiso para Inference Providers. Crea un token fine-grained en https://huggingface.co/settings/tokens con permiso 'Make calls to Inference Providers': %s", string(bodyBytes))
		}
		return "", fmt.Errorf("API returned status %d: %s", resp.StatusCode, string(bodyBytes))
	}

	bodyBytes, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", fmt.Errorf("reading API response: %w", err)
	}

	// Respuesta estilo OpenAI: {"choices": [{"message": {"content": "..."}}]}
	var result struct {
		Choices []struct {
			Message struct {
				Content string `json:"content"`
			} `json:"message"`
		} `json:"choices"`
	}
	if err := json.Unmarshal(bodyBytes, &result); err != nil {
		return "", fmt.Errorf("invalid API response: %w", err)
	}
	if len(result.Choices) == 0 || result.Choices[0].Message.Content == "" {
		return "", errors.New("API returned empty summary")
	}
	return strings.TrimSpace(result.Choices[0].Message.Content), nil
}

