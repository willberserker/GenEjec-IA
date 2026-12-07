<?xml version="1.0" encoding="UTF-8"?>

<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:mml="http://www.w3.org/1998/Math/MathML"
    xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"
    exclude-result-prefixes="mml">

    <xsl:output method="xml" encoding="UTF-8"/>

    <!-- Ecuación principal -->
    <xsl:template match="/mml:math">
        <m:oMath>
            <xsl:apply-templates/>
        </m:oMath>
    </xsl:template>

    <!-- Agrupación de expresiones -->
    <xsl:template match="mml:mrow">
        <xsl:apply-templates/>
    </xsl:template>

    <!-- Números, variables, operadores y texto -->
    <xsl:template match="mml:mn|mml:mi|mml:mo|mml:mtext">
        <m:r>
            <m:t xml:space="preserve"><xsl:value-of select="."/></m:t>
        </m:r>
    </xsl:template>

    <!-- Fracciones -->
    <xsl:template match="mml:mfrac">
        <m:f>
            <m:num>
                <xsl:apply-templates select="*[1]"/>
            </m:num>
            <m:den>
                <xsl:apply-templates select="*[2]"/>
            </m:den>
        </m:f>
    </xsl:template>

    <!-- Potencias -->
    <xsl:template match="mml:msup">
        <m:sSup>
            <m:e>
                <xsl:apply-templates select="*[1]"/>
            </m:e>
            <m:sup>
                <xsl:apply-templates select="*[2]"/>
            </m:sup>
        </m:sSup>
    </xsl:template>

    <!-- Subíndices -->
    <xsl:template match="mml:msub">
        <m:sSub>
            <m:e>
                <xsl:apply-templates select="*[1]"/>
            </m:e>
            <m:sub>
                <xsl:apply-templates select="*[2]"/>
            </m:sub>
        </m:sSub>
    </xsl:template>

    <!-- Subíndices y exponentes combinados -->
    <xsl:template match="mml:msubsup">
        <m:sSubSup>
            <m:e>
                <xsl:apply-templates select="*[1]"/>
            </m:e>
            <m:sub>
                <xsl:apply-templates select="*[2]"/>
            </m:sub>
            <m:sup>
                <xsl:apply-templates select="*[3]"/>
            </m:sup>
        </m:sSubSup>
    </xsl:template>

    <!-- Raíces cuadradas -->
    <xsl:template match="mml:msqrt">
        <m:rad>
            <m:radPr>
                <m:degHide m:val="1"/>
            </m:radPr>
            <m:deg/>
            <m:e>
                <xsl:apply-templates/>
            </m:e>
        </m:rad>
    </xsl:template>

    <!-- Raíces de índice arbitrario -->
    <xsl:template match="mml:mroot">
        <m:rad>
            <m:deg>
                <xsl:apply-templates select="*[2]"/>
            </m:deg>
            <m:e>
                <xsl:apply-templates select="*[1]"/>
            </m:e>
        </m:rad>
    </xsl:template>

    <!-- Detectar estructuras no compatibles -->
    <xsl:template match="mml:*" priority="-1">
        <xsl:message terminate="yes">
            Estructura MathML no compatible:
            <xsl:value-of select="local-name()"/>
        </xsl:message>
    </xsl:template>

</xsl:stylesheet>