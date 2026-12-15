"""The syntax of project wrap, shared by the command, help and reference drawing."""

from devcapsule.cli_grammar import Arg, CommandSyntax, Flag, Grammar, Many1, Opt, Option, Refusal, Section, Seq, Track

__all__ = ["WRAP"]


def _answer(family: str, help_text: str, *, qualifier: tuple[str, str] | None = None) -> Opt:
    return Opt(Option(f"--{family}", "NAME", f"carrier_{family}", help_text,
                      additional=("VALUE",), qualifier=qualifier, repeatable=True))


_WRAP = CommandSyntax("wrap", (
    Track(Seq((
        Opt(Option("--path", "NAME", "path", "Destination for a single URL.")),
        Opt(Option("--upstream", "URL", "upstream", "Original repository of a single fork.")),
        Opt(Option("--require", "CAPABILITY", "require", "Require a tool such as java or 'java>=17'. Repeatable.", repeatable=True)),
        Opt(Option("--ide", "IDE", "ide", "IDE for this checkout, such as eclipse.")),
        Opt(Option("--with", "CAPABILITY", "capabilities", "Add a tool for this checkout. Repeatable.", repeatable=True)),
        Opt(Option("--name", "NAME", "project_name", "Project display name.")),
        Opt(Option("--slug", "SLUG", "slug", "Project identity slug.")),
        Opt(Option("--creator", "CREATOR", "creator", "Project creator URL or email address.")),
        Opt(Option("--project-mount", "PATH", "project_mount", "Project path inside the capsule.")),
        Opt(Flag("--unverified", "allow_unverified", "Allow an unverified combination with a warning.")),
        _answer("set", "Set a checkout value. Repeatable."),
        _answer("bind", "Bind a checkout input. Repeatable."),
        _answer("authorize", "Authorize access. Repeatable. Give --justify immediately after the value to supply a reason.",
                qualifier=("--justify", "JUSTIFICATION")),
        Many1(Arg("sources", ("DIR_OR_URL",), help="Git checkout inside the wrapper or URL to clone. Give one or more.")),
    )), "Wrap Git checkouts and URLs as submodules."),
), refusals=(Refusal("Give at least one source directory or URL.", words=0),))

WRAP = Grammar("devcapsule project", (Section("Wrap repositories", (_WRAP,)),))
