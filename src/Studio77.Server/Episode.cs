using System.Text.Json;
using System.Text.Json.Serialization;
using Studio77.Domain;

namespace Studio77.Server;

public sealed record Question(QuestionKind Kind, int Answer, string Prompt, string Explanation,
    string[]? Options = null, string? Image = null, string? Memory = null);

public static class Episode
{
    public static Question[] Load(bool smoke) => Read(smoke ? "smoke.json" : "pilot.json");

    public static Question[] LoadEncore() => Read("encore.json");

    internal static Question[] Read(string file, bool requireFinal = true)
    {
        var path = Path.Combine(AppContext.BaseDirectory, "Episodes", file);
        using var stream = File.OpenRead(path);
        var settings = new JsonSerializerOptions(JsonSerializerDefaults.Web)
        {
            Converters = { new JsonStringEnumConverter<QuestionKind>(allowIntegerValues: false) },
            RespectRequiredConstructorParameters = true,
            RespectNullableAnnotations = true
        };

        var questions = JsonSerializer.Deserialize<Question[]>(stream, settings);
        Validate(questions, requireFinal);
        return questions;
    }

    public static void Validate([System.Diagnostics.CodeAnalysis.NotNull] Question[]? questions, bool requireFinal = true)
    {
        if (questions is not { Length: > 0 } || (requireFinal && questions[^1]?.Kind != QuestionKind.Final))
        {
            throw new InvalidDataException("A show must end with a final question.");
        }

        for (var index = 0; index < questions.Length; index++)
        {
            var question = questions[index];
            if (question is null || !Enum.IsDefined(question.Kind) ||
                string.IsNullOrWhiteSpace(question.Prompt) || string.IsNullOrWhiteSpace(question.Explanation))
            {
                throw new InvalidDataException($"Invalid question at position {index + 1}.");
            }

            if (question.Kind == QuestionKind.Final && index != questions.Length - 1)
            {
                throw new InvalidDataException("Only the last question may be a final.");
            }

            var count = question.Kind.ChoiceCount();
            if (count == 0)
            {
                if (question.Options is { Length: > 0 })
                    throw new InvalidDataException($"Numeric question {index + 1} cannot have choices.");

                continue;
            }

            var options = question.Options;
            if (options?.Length != count || options.Any(string.IsNullOrWhiteSpace) ||
                options.Select(option => option.Trim()).Distinct(StringComparer.OrdinalIgnoreCase).Count() != count ||
                (question.Kind == QuestionKind.Picture && string.IsNullOrWhiteSpace(question.Image)) ||
                (question.Kind == QuestionKind.Five && string.IsNullOrWhiteSpace(question.Memory)) ||
                !question.Kind.Accepts(question.Answer))
            {
                throw new InvalidDataException($"Invalid multiple-choice question: {question.Prompt}");
            }
        }
    }
}
